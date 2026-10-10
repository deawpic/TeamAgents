"""
Deterministic State Machine (Harness Control Plane).
Decides state transitions, validates gates, manages the call-stack, and routes agents deterministically.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from harness.schemas import (
    AgentAction,
    SystemState,
    TaskFrame,
    TaskStatus,
    StructuredOutput,
    TaskBudget,
)
from harness.task_stack import TaskStackManager
from harness.verifier import DeterministicVerifier, VerificationResult
from harness.sanitizer import OutputSanitizer


@dataclass
class TransitionResult:
    success: bool
    previous_state: SystemState
    new_state: SystemState
    next_agent: Optional[str]
    message: str
    rejection_feedback: Optional[str] = None
    verification_result: Optional[VerificationResult] = None


class DeterministicStateMachine:
    """The central deterministic orchestrator."""

    def __init__(self, stack_manager: TaskStackManager, workspace_root: str = "."):
        self.stack = stack_manager
        self.verifier = DeterministicVerifier(workspace_root)
        self.workspace_root = workspace_root

    @property
    def current_state(self) -> SystemState:
        return self.stack.current_state

    def step_with_raw_output(self, raw_output: str) -> TransitionResult:
        """Parses raw agent output, sanitizes, and executes transition."""
        structured_out, error = OutputSanitizer.parse_structured_output(raw_output)
        if error or not structured_out:
            # Rejection due to malformed output
            top = self.stack.peek()
            curr_state = self.current_state
            if top:
                top.budget.record_retry()
                self.stack.save()
            return TransitionResult(
                success=False,
                previous_state=curr_state,
                new_state=curr_state,
                next_agent=top.assigned_agent if top else None,
                message="Structured Output parsing failed.",
                rejection_feedback=f"Output must be valid JSON: {error}",
            )

        return self.transition(structured_out)

    def transition(self, output: StructuredOutput) -> TransitionResult:
        """Executes a deterministic state transition based on StructuredOutput."""
        prev_state = self.current_state
        top = self.stack.peek()

        if not top and output.action != AgentAction.PUSH_TASK:
            return TransitionResult(
                success=False,
                previous_state=prev_state,
                new_state=SystemState.IDLE,
                next_agent=None,
                message="Cannot transition: Task stack is empty.",
            )

        action = output.action

        # Update tokens if provided in metrics
        tokens = int(output.metrics.get("tokens_estimated", 0)) if output.metrics else 0
        if top and tokens > 0:
            top.budget.add_tokens(tokens)

        # -------------------------------------------------------------------
        # 1. Action: PUSH_TASK (Decompose task into subtasks)
        # -------------------------------------------------------------------
        if action == AgentAction.PUSH_TASK:
            if not output.subtasks:
                return TransitionResult(
                    success=False,
                    previous_state=prev_state,
                    new_state=prev_state,
                    next_agent=top.assigned_agent if top else None,
                    message="action='push_task' requires 'subtasks' list.",
                    rejection_feedback="Please provide at least one subtask in 'subtasks'.",
                )

            # Push subtasks in reverse so first subtask ends up on top
            parent_id = top.task_id if top else None
            pushed_tasks: List[TaskFrame] = []
            for sub_data in reversed(output.subtasks):
                task_id = str(sub_data.get("task_id", f"SUB-{len(self.stack.stack) + 1}"))
                sub_frame = TaskFrame(
                    task_id=task_id,
                    parent_id=parent_id,
                    title=str(sub_data.get("title", "")),
                    description=str(sub_data.get("description", "")),
                    assigned_agent=str(sub_data.get("assigned_agent", "backend_agent")),
                    status=TaskStatus.PENDING,
                )
                self.stack.push(sub_frame)
                pushed_tasks.append(sub_frame)

            new_top = self.stack.peek()
            next_agent = new_top.assigned_agent if new_top else "backend_agent"
            new_state = SystemState.CODING

            self.stack.set_system_state(new_state)
            return TransitionResult(
                success=True,
                previous_state=prev_state,
                new_state=new_state,
                next_agent=next_agent,
                message=f"Pushed {len(output.subtasks)} subtask(s) to stack.",
            )

        # -------------------------------------------------------------------
        # 2. Action: REQUEST_REVIEW or COMPLETE from Coder / Implementer
        # -------------------------------------------------------------------
        elif action in (AgentAction.REQUEST_REVIEW, AgentAction.COMPLETE):
            assert top is not None

            # Record any new artifacts
            if output.artifacts:
                self.stack.update_top(artifacts=output.artifacts)

            # Fast Local Verification Gate
            ver_res = self.verifier.verify_artifacts(top.artifacts)

            if not ver_res.passed:
                # REJECT: Syntax or File missing. Do NOT call reviewer.
                top.budget.record_retry()
                if top.budget.is_exhausted():
                    # Circuit Breaker tripped
                    self.stack.set_system_state(SystemState.ESCALATED)
                    return TransitionResult(
                        success=False,
                        previous_state=prev_state,
                        new_state=SystemState.ESCALATED,
                        next_agent=None,
                        message="Circuit breaker tripped: Max retries exceeded during pre-handoff verification.",
                        rejection_feedback=ver_res.summary(),
                        verification_result=ver_res,
                    )

                self.stack.set_system_state(SystemState.CODING)
                return TransitionResult(
                    success=False,
                    previous_state=prev_state,
                    new_state=SystemState.CODING,
                    next_agent=top.assigned_agent,
                    message="Pre-handoff verification failed. Handed back to implementer.",
                    rejection_feedback=ver_res.summary(),
                    verification_result=ver_res,
                )

            # Verification Passed -> Deterministically route to Reviewer
            self.stack.update_top(status=TaskStatus.WAITING_REVIEW)
            new_state = SystemState.REVIEWING
            next_agent = "reviewer_agent"
            self.stack.set_system_state(new_state)

            return TransitionResult(
                success=True,
                previous_state=prev_state,
                new_state=new_state,
                next_agent=next_agent,
                message="Pre-handoff verification passed. Handed off to Reviewer.",
                verification_result=ver_res,
            )

        # -------------------------------------------------------------------
        # 3. Action: SUBMIT_REVIEW from Reviewer
        # -------------------------------------------------------------------
        elif action == AgentAction.SUBMIT_REVIEW:
            assert top is not None

            if output.status == "changes_requested":
                top.budget.record_retry()
                if top.budget.is_exhausted():
                    self.stack.set_system_state(SystemState.ESCALATED)
                    return TransitionResult(
                        success=False,
                        previous_state=prev_state,
                        new_state=SystemState.ESCALATED,
                        next_agent=None,
                        message="Circuit breaker tripped: Max review iterations exceeded.",
                        rejection_feedback=output.review_feedback or "Max review iterations exceeded.",
                    )

                # Return to original implementer
                self.stack.update_top(status=TaskStatus.IN_PROGRESS)
                new_state = SystemState.CODING
                next_agent = top.assigned_agent
                self.stack.set_system_state(new_state)

                return TransitionResult(
                    success=True,
                    previous_state=prev_state,
                    new_state=new_state,
                    next_agent=next_agent,
                    message="Changes requested by Reviewer. Routed back to implementer.",
                    rejection_feedback=output.review_feedback,
                )

            elif output.status in ("approved", "completed"):
                # Review Approved -> Transition to QA Gate or POP
                new_state = SystemState.QA_VERIFICATION
                next_agent = "qa_agent"
                self.stack.update_top(status=TaskStatus.VERIFYING)
                self.stack.set_system_state(new_state)

                return TransitionResult(
                    success=True,
                    previous_state=prev_state,
                    new_state=new_state,
                    next_agent=next_agent,
                    message="Review approved. Transitioned to QA Verification Gate.",
                )

        # -------------------------------------------------------------------
        # 4. Action: POP_TASK (Completed and Verified)
        # -------------------------------------------------------------------
        elif action == AgentAction.POP_TASK:
            popped = self.stack.pop(completion_summary=output.summary)
            if self.stack.is_empty():
                new_state = SystemState.COMPLETED
                self.stack.set_system_state(new_state)
                return TransitionResult(
                    success=True,
                    previous_state=prev_state,
                    new_state=new_state,
                    next_agent=None,
                    message=f"Task {popped.task_id if popped else ''} popped. All tasks completed!",
                )
            else:
                new_top = self.stack.peek()
                new_state = SystemState.CODING
                next_agent = new_top.assigned_agent if new_top else "backend_agent"
                self.stack.set_system_state(new_state)
                return TransitionResult(
                    success=True,
                    previous_state=prev_state,
                    new_state=new_state,
                    next_agent=next_agent,
                    message=f"Task {popped.task_id if popped else ''} popped. Resuming parent task {new_top.task_id if new_top else ''}.",
                )

        # -------------------------------------------------------------------
        # 5. Action: FAIL
        # -------------------------------------------------------------------
        elif action == AgentAction.FAIL:
            assert top is not None
            top.status = TaskStatus.FAILED
            new_state = SystemState.ESCALATED
            self.stack.set_system_state(new_state)
            return TransitionResult(
                success=False,
                previous_state=prev_state,
                new_state=new_state,
                next_agent=None,
                message=f"Task failed: {output.summary}",
                rejection_feedback=output.summary,
            )

        # Default fallback
        return TransitionResult(
            success=False,
            previous_state=prev_state,
            new_state=prev_state,
            next_agent=top.assigned_agent if top else None,
            message=f"Unhandled action '{action.value}'.",
        )
