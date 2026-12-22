"""Axial spondyloarthritis pack: ASAS-style referral criterion and SPARTAN-style points."""

from datetime import date

from app.rules.codes import load_codes, matches
from app.rules.pack import CriterionOutcome, Evidence, Facts, PackResult


def _cite(e: Evidence) -> dict:
    return {
        "source": e.source,
        "kind": e.kind,
        "code": e.code,
        "text": e.text,
        "date": e.when.isoformat() if e.when else None,
    }


def _order(items: list[Evidence]) -> list[Evidence]:
    return sorted(items, key=lambda e: (e.when or date.min, e.source))


def _years_between(start: date, end: date) -> int:
    return end.year - start.year - ((end.month, end.day) < (start.month, start.day))


class AxSpaPack:
    name = "axspa"

    def evaluate(self, facts: Facts) -> PackResult:
        cfg = load_codes(self.name)
        lists = cfg["code_lists"]
        live = [e for e in facts.evidence if not e.negated]

        def found(key: str) -> list[Evidence]:
            return _order([e for e in live if matches(lists[key], e.code, e.text)])

        pain = [e for e in found("back_pain_icd10") if e.kind in ("condition", "claim")]
        flags = {
            "inflammatory_back_pain": found("inflammatory_back_pain"),
            "hla_b27": [e for e in found("hla_b27_loinc") if "negative" not in e.text.lower()],
            "sacroiliitis": found("sacroiliitis_icd10"),
        }
        dates = [e.when for e in facts.evidence if e.when]
        reference = max(dates) if dates else None
        onset = next((e.when for e in pain if e.when), None)

        chronic = bool(
            onset and reference and (reference - onset).days >= cfg["asas"]["min_pain_days"]
        )
        early = bool(
            onset
            and facts.birth_date
            and _years_between(facts.birth_date, onset) < cfg["asas"]["onset_age_below"]
        )
        flag_names = [k for k, v in flags.items() if v]
        asas_met = chronic and early and bool(flag_names)
        asas_cited: list[dict] = []
        if asas_met:
            asas_cited = [_cite(pain[0])] + [_cite(flags[k][0]) for k in flag_names]
        criteria = [
            CriterionOutcome(
                "asas",
                "ASAS-style: chronic back pain of 3+ months starting before age 45 with a flag",
                asas_met,
                None,
                tuple(asas_cited),
            )
        ]

        spartan = cfg["spartan"]
        age = (
            _years_between(facts.birth_date, reference) if facts.birth_date and reference else None
        )
        total: int | None = None
        if age is not None and age <= spartan["max_age"]:
            total = 0
            earned = {"chronic_back_pain": pain[:1] if chronic else [], **flags}
            for key, value in spartan["points"].items():
                hits = earned[key]
                pts = value if hits else 0
                total += pts
                criteria.append(
                    CriterionOutcome(
                        f"spartan_{key}",
                        f"SPARTAN-style: {key.replace('_', ' ')}",
                        bool(hits),
                        pts,
                        (_cite(hits[0]),) if hits else (),
                    )
                )
        threshold = spartan["threshold"]
        if asas_met:
            tier = "high"
        elif total is not None and total >= threshold:
            tier = "medium"
        else:
            tier = "low"
        return PackResult(tuple(criteria), tier, total, threshold if total is not None else None)
