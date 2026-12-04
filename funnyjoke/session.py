"""Workshop state, and saving it."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class Candidate:
    text: str
    mechanism: str = ""
    round: int = 0
    rating: int | None = None


@dataclass
class Session:
    topic: str = ""
    attitude: str = ""
    specifics: list[str] = field(default_factory=list)
    audience: str = ""
    form: str = "one-liner"
    banned: list[str] = field(default_factory=list)
    handles: list[str] = field(default_factory=list)
    associations: dict[str, list[str]] = field(default_factory=dict)
    starred: list[str] = field(default_factory=list)
    setups: list[dict] = field(default_factory=list)
    chosen_setup: dict | None = None
    candidates: list[Candidate] = field(default_factory=list)
    rounds: int = 0
    final: str = ""
    started: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def top(self, n: int = 10, min_rating: int = 1) -> list[Candidate]:
        rated = [c for c in self.candidates if c.rating is not None and c.rating >= min_rating]
        # stable sort keeps newer rounds after older ones at equal rating
        return sorted(rated, key=lambda c: -c.rating)[:n]

    def to_dict(self) -> dict:
        return asdict(self)

    def save(self, out_dir: Path) -> Path:
        sessions = out_dir / "sessions"
        sessions.mkdir(parents=True, exist_ok=True)
        stamp = self.started.replace(":", "").replace("-", "")
        path = sessions / f"{stamp}.json"
        path.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False))
        return path

    def append_final(self, out_dir: Path) -> Path:
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / "jokes.md"
        new = not path.exists()
        with path.open("a", encoding="utf-8") as f:
            if new:
                f.write("# Jokes\n\n")
            f.write(f"## {self.topic} ({self.started[:10]})\n\n{self.final}\n\n")
        return path
