"""Runs a condition pack on a patient's facts."""

from app.rules.axspa import AxSpaPack
from app.rules.pack import ConditionPack, Facts, PackResult

PACKS: dict[str, ConditionPack] = {"axspa": AxSpaPack()}


def run_engine(facts: Facts, pack: str = "axspa") -> PackResult:
    return PACKS[pack].evaluate(facts)
