"""
Sanitizer and Local JSON Repair Engine.
Extracts and repairs JSON from LLM outputs without calling external LLMs (Zero Token Cost).
"""

from __future__ import annotations
import json
import re
from typing import Any, Dict, Optional, Tuple
from harness.schemas import StructuredOutput


class OutputSanitizer:
    """Extracts, repairs, and validates StructuredOutput from raw agent strings."""

    @staticmethod
    def extract_json_block(text: str) -> Optional[str]:
        """Extracts JSON substring from markdown code blocks or curly braces."""
        if not text or not text.strip():
            return None

        # 1. Try markdown code block ```json ... ``` or ``` ... ```
        code_block_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
        if code_block_match:
            candidate = code_block_match.group(1).strip()
            if candidate.startswith("{") and candidate.endswith("}"):
                return candidate

        # 2. Find outermost curly braces { ... }
        start_idx = text.find("{")
        end_idx = text.rfind("}")
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            return text[start_idx : end_idx + 1].strip()

        return None

    @classmethod
    def local_repair_json(cls, raw_json: str) -> str:
        """Applies deterministic regex rules to fix common LLM JSON syntax bugs."""
        cleaned = raw_json.strip()

        # Remove trailing commas before closing braces/brackets: ,} -> } and ,] -> ]
        cleaned = re.sub(r",\s*([\]}])", r"\1", cleaned)

        # Fix single quotes around keys or string values to double quotes
        # Replace 'key': with "key":
        cleaned = re.sub(r"(?<=[{\s,])'([a-zA-Z0-9_]+)'\s*:", r'"\1":', cleaned)

        # Replace : 'value' with : "value"
        cleaned = re.sub(r':\s*\'([^\'\\]*(?:\\.[^\'\\]*)*)\'', r': "\1"', cleaned)

        # Replace python True/False/None with true/false/null
        cleaned = re.sub(r"\bTrue\b", "true", cleaned)
        cleaned = re.sub(r"\bFalse\b", "false", cleaned)
        cleaned = re.sub(r"\bNone\b", "null", cleaned)

        return cleaned

    @classmethod
    def parse_structured_output(cls, raw_text: str) -> Tuple[Optional[StructuredOutput], Optional[str]]:
        """
        Parses raw text into StructuredOutput.
        Returns:
            (StructuredOutput, None) on success
            (None, error_message) on failure
        """
        json_candidate = cls.extract_json_block(raw_text)
        if not json_candidate:
            return None, "No JSON object found in output. Ensure output contains a valid JSON block."

        # Attempt 1: Direct JSON parse
        try:
            data = json.loads(json_candidate)
            if isinstance(data, dict):
                return StructuredOutput.from_dict(data), None
        except json.JSONDecodeError:
            pass

        # Attempt 2: Local Repair
        repaired = cls.local_repair_json(json_candidate)
        try:
            data = json.loads(repaired)
            if isinstance(data, dict):
                return StructuredOutput.from_dict(data), None
            return None, "Parsed JSON is not an object/dictionary."
        except json.JSONDecodeError as err:
            return None, f"JSON syntax error could not be repaired locally: {str(err)}"
