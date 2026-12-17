"""Bulgu ve rapor modeli."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any

_POINTS = {"high": 40, "medium": 18, "low": 6, "info": 0}


@dataclass
class Finding:
    severity: str
    title: str
    detail: str = ""
    driver: str = ""

    @property
    def points(self) -> int:
        return _POINTS.get(self.severity, 0)


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)

    def add(self, severity: str, title: str, detail: str = "", driver: str = "") -> None:
        self.findings.append(Finding(severity, title, detail, driver))

    @property
    def score(self) -> int:
        return min(100, sum(f.points for f in self.findings))

    @property
    def verdict(self) -> str:
        s = self.score
        return "Tehlikeli" if s >= 40 else "Şüpheli" if s >= 15 else "Temiz"

    def to_dict(self) -> dict[str, Any]:
        return {"score": self.score, "verdict": self.verdict,
                "findings": [asdict(f) | {"points": f.points} for f in self.findings]}
