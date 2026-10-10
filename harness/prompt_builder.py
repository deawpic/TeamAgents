"""
Prompt on Demand Builder (JIT Context Assembler).
Constructs minimal, token-optimized, grounded prompts just-in-time for the target agent.
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, List, Optional

from harness.schemas import TaskFrame
from harness.git_diff import GitDeltaExtractor


ROLE_SKILL_MAP: Dict[str, str] = {
    "pm_agent": ".agents/skills/product-management/SKILL.md",
    "architect_agent": ".agents/skills/software-architecture/SKILL.md",
    "backend_agent": ".agents/skills/backend-development/SKILL.md",
    "frontend_agent": ".agents/skills/frontend-development/SKILL.md",
    "qa_agent": ".agents/skills/qa-automation/SKILL.md",
    "reviewer_agent": ".agents/skills/anti-hallucination-guardian/SKILL.md",
}


STRUCTURED_OUTPUT_INSTRUCTIONS = """
### 📋 MANDATORY STRUCTURED OUTPUT FORMAT
You MUST respond with a single valid JSON object adhering to this schema:
```json
{
  "action": "complete | pop_task | push_task | request_review | submit_review | fail",
  "status": "completed | in_progress | changes_requested | approved | failed",
  "summary": "Concise 1-2 sentence description of work completed or feedback",
  "artifacts": [
    "path/to/created_or_modified_file.py"
  ],
  "subtasks": [
    {
      "task_id": "SUBTASK-xxx",
      "title": "Subtask title",
      "assigned_agent": "backend_agent | frontend_agent | qa_agent",
      "description": "Details"
    }
  ],
  "review_feedback": null,
  "metrics": {
    "tokens_estimated": 500
  }
}
```
* Note: 'subtasks' is only required when action is 'push_task'.
* 'review_feedback' is required when status is 'changes_requested'.
"""


class PromptOnDemandBuilder:
    """Assembles fresh, zero-bloat JIT prompts for agents."""

    def __init__(self, workspace_root: str = "."):
        self.workspace_root = Path(workspace_root).resolve()
        self.delta_extractor = GitDeltaExtractor(str(self.workspace_root))

    def load_skill_template(self, agent_role: str) -> str:
        """Loads persona and guidelines from .agents/skills/<role>/SKILL.md."""
        skill_rel_path = ROLE_SKILL_MAP.get(agent_role)
        if skill_rel_path:
            skill_path = self.workspace_root / skill_rel_path
            if skill_path.exists():
                try:
                    with open(skill_path, "r", encoding="utf-8") as f:
                        return f.read().strip()
                except Exception:
                    pass

        # Fallback minimal persona
        return f"You are {agent_role}, a professional autonomous software engineering agent."

    def build_prompt(
        self,
        task: TaskFrame,
        target_agent: Optional[str] = None,
        extra_instructions: Optional[str] = None,
        include_diff: bool = True,
    ) -> str:
        """
        Builds a complete, token-optimized prompt on demand.
        Combines:
        1. Agent Persona/Template
        2. Top of Stack (Current Task)
        3. Artifacts Delta (Git diff / snippets)
        4. Anti-hallucination directives
        5. Structured Output Contract
        """
        agent = target_agent or task.assigned_agent
        template = self.load_skill_template(agent)

        prompt_parts: List[str] = []

        # 1. System/Skill Header
        prompt_parts.append(f"# ROLE PROFILE: {agent}")
        prompt_parts.append(template)
        prompt_parts.append("\n---\n")

        # 2. Top of Stack Focus
        prompt_parts.append("## 🎯 CURRENT TASK (Top of Stack)")
        prompt_parts.append(f"- **Task ID**: {task.task_id}")
        if task.parent_id:
            prompt_parts.append(f"- **Parent Task**: {task.parent_id}")
        prompt_parts.append(f"- **Title**: {task.title}")
        prompt_parts.append(f"- **Current Status**: {task.status.value}")
        prompt_parts.append(f"- **Retry Attempt**: {task.budget.current_retries} / {task.budget.max_retries}")
        prompt_parts.append(f"\n### Task Description:\n{task.description}\n")

        # 3. Artifacts & Git Unified Diff
        if task.artifacts:
            prompt_parts.append("### 📦 Associated Artifacts:")
            for art in task.artifacts:
                prompt_parts.append(f"- `{art}`")

            if include_diff:
                diff_content = self.delta_extractor.get_diff(task.artifacts)
                if diff_content:
                    prompt_parts.append("\n### 🔍 Git Delta (Unified Diff):")
                    prompt_parts.append(f"```diff\n{diff_content}\n```")
                else:
                    # Snippet fallback
                    prompt_parts.append("\n### 📄 File Snippets:")
                    for art in task.artifacts[:2]:
                        snippet = self.delta_extractor.get_file_content_snippet(art, max_lines=60)
                        prompt_parts.append(f"**{art}:**\n```\n{snippet}\n```")

        # 4. Extra instructions / Feedback
        if extra_instructions:
            prompt_parts.append(f"\n### ⚠️ Notice / Specific Directives:\n{extra_instructions}\n")

        # 5. Anti-Hallucination & Token Optimization Directives
        prompt_parts.append("\n## 🛡️ EXECUTION DIRECTIVES (Zero-Test & Anti-Hallucination)")
        prompt_parts.append(
            "- **Grounding First**: Never invent file names or phantom APIs. Inspect actual files before referencing.\n"
            "- **Zero-Test by Default**: DO NOT write or execute unit tests unless the task explicitly requested them.\n"
            "- **Deterministic Verification**: Verify code with fast static checks (exit code 0).\n"
        )

        # 6. Structured Output Contract
        prompt_parts.append(STRUCTURED_OUTPUT_INSTRUCTIONS)

        return "\n".join(prompt_parts)
