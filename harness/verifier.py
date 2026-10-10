"""
Deterministic Ground-Truth Verifier (Pre-Handoff Fast Gate).
Performs lightweight syntax/type/file checks locally before allowing state transitions.
Ensures zero token waste on Reviewer if code is broken.
"""

from __future__ import annotations
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import List, Tuple


@dataclass
class VerificationResult:
    passed: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    verified_files: List[str] = field(default_factory=list)

    def summary(self) -> str:
        if self.passed:
            return f"Deterministic Verification Passed ({len(self.verified_files)} files verified)."
        return f"Deterministic Verification Failed with {len(self.errors)} error(s): " + "; ".join(self.errors[:3])


class DeterministicVerifier:
    """Fast ground-truth verification without invoking LLMs."""

    def __init__(self, workspace_root: str = "."):
        self.workspace_root = Path(workspace_root).resolve()

    def verify_artifacts(self, artifact_paths: List[str]) -> VerificationResult:
        """
        Verifies that:
        1. All declared artifact files physically exist.
        2. Syntax is valid (py_compile for python, json parse for json).
        """
        result = VerificationResult(passed=True)

        if not artifact_paths:
            result.warnings.append("No artifacts declared for verification.")
            return result

        for raw_path in artifact_paths:
            path = Path(raw_path)
            if not path.is_absolute():
                path = self.workspace_root / path

            # 1. Physical existence check
            if not path.exists():
                result.passed = False
                result.errors.append(f"Physical file missing (Hallucinated artifact): {raw_path}")
                continue

            if not path.is_file():
                result.passed = False
                result.errors.append(f"Artifact path is not a regular file: {raw_path}")
                continue

            result.verified_files.append(str(path))

            # 2. Syntax validation based on extension
            ext = path.suffix.lower()

            if ext == ".py":
                # Fast Python syntax compilation check
                py_valid, py_err = self._verify_python_syntax(path)
                if not py_valid:
                    result.passed = False
                    result.errors.append(f"Python syntax error in {path.name}: {py_err}")

            elif ext == ".json":
                # JSON validation check
                json_valid, json_err = self._verify_json_syntax(path)
                if not json_valid:
                    result.passed = False
                    result.errors.append(f"Invalid JSON syntax in {path.name}: {json_err}")

        return result

    def _verify_python_syntax(self, file_path: Path) -> Tuple[bool, str]:
        """Runs py_compile in a sub-process to check syntax without executing code."""
        cmd = [sys.executable, "-m", "py_compile", str(file_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            return True, ""
        err_msg = res.stderr.strip().splitlines()[-1] if res.stderr.strip() else "Unknown syntax error"
        return False, err_msg

    def _verify_json_syntax(self, file_path: Path) -> Tuple[bool, str]:
        """Checks if a JSON file is well-formed."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                json.load(f)
            return True, ""
        except Exception as e:
            return False, str(e)
