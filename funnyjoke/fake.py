"""Offline stand-in for the LLM, used by ``--dry-run`` and the tests."""

from __future__ import annotations

from typing import Any


class FakeLLM:
    model = "dry-run"

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def chat_json(
        self, system: str, user: str, temperature: float | None = None, stage: str = ""
    ) -> Any:
        self.calls.append((stage, user))
        n = sum(1 for s, _ in self.calls if s == stage)
        if stage == "hacks":
            return {"hacks": [f"Obvious joke #{i}" for i in range(1, 11)]}
        if stage == "handles":
            return {"handles": ["handle A", "handle B", "handle C", "handle D", "handle E", "handle F"]}
        if stage == "associations":
            return {"associations": [f"association {n}.{i}" for i in range(1, 16)]}
        if stage == "setups":
            return {
                "setups": [
                    {
                        "setup": f"Sample setup {i}.",
                        "target_assumption": "The audience assumes the normal meaning.",
                        "connector": "normal",
                        "reinterpretations": ["the other meaning", "a third meaning"],
                    }
                    for i in range(1, 6)
                ]
            }
        if stage == "punchlines":
            mechs = ["reinterpretation", "exaggeration", "reversal", "specificity", "misdirection"]
            return {
                "jokes": [{"text": f"Sample joke {i}.", "mechanism": mechs[i % len(mechs)]} for i in range(1, 26)]
            }
        if stage == "punchup":
            return {
                "jokes": [
                    {"text": f"Round {n} punch-up {i}.", "mechanism": "variation", "based_on": "Sample joke"}
                    for i in range(1, 13)
                ]
            }
        if stage == "polish":
            return {"versions": [f"Polished version {i}." for i in range(1, 6)]}
        raise ValueError(f"FakeLLM has no canned reply for stage {stage!r}")
