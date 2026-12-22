"""The interface a condition pack implements, and the plain data it exchanges."""

from dataclasses import dataclass, field
from datetime import date
from typing import Protocol


@dataclass(frozen=True)
class Evidence:
    """One piece of patient data: a condition, observation, finding or claim."""

    kind: str
    source: str  # e.g. "fhir_resource:<id>", "claim_line:<id>"
    code: str | None
    text: str
    when: date | None = None
    negated: bool = False


@dataclass(frozen=True)
class Facts:
    birth_date: date | None
    evidence: tuple[Evidence, ...] = ()


@dataclass(frozen=True)
class CriterionOutcome:
    key: str
    label: str
    met: bool
    points: int | None = None
    cited: tuple[dict, ...] = ()


@dataclass(frozen=True)
class PackResult:
    criteria: tuple[CriterionOutcome, ...]
    tier: str
    spartan_points: int | None = None
    spartan_threshold: int | None = None
    notes: list[str] = field(default_factory=list)


class ConditionPack(Protocol):
    name: str

    def evaluate(self, facts: Facts) -> PackResult: ...
