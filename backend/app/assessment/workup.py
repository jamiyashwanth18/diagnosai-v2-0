"""Suggested workup: decision-support wording only, tied to the patient's own evidence.

Items are suggestions to consider. None orders, schedules or bills anything, and none
names a treatment.
"""

import re

from app.schemas import EvidenceItemRead, WorkupSuggestionRead

BACK_PAIN = re.compile(r"back pain|inflammatory|stiffness", re.I)
HLA = re.compile(r"hla-?b27", re.I)
IMAGING = re.compile(r"\bmri\b|sacroil|sclerosis|marrow|iliac", re.I)
UVEITIS = re.compile(r"uveitis", re.I)


def _find(items: list[EvidenceItemRead], pattern: re.Pattern) -> list[EvidenceItemRead]:
    return [i for i in items if pattern.search(f"{i.label} {i.detail or ''}")][:3]


def _cite(found: list[EvidenceItemRead]) -> str:
    return "; ".join((i.detail or i.label)[:100] for i in found[:2])


def build_workup(items: list[EvidenceItemRead], tier: str) -> list[WorkupSuggestionRead]:
    """Build the suggestions from the patient's non-negated evidence items."""
    back, hla, imaging, uveitis = (_find(items, p) for p in (BACK_PAIN, HLA, IMAGING, UVEITIS))
    out: list[WorkupSuggestionRead] = []

    if back:
        out.append(
            WorkupSuggestionRead(
                text="Consider CRP and ESR to look at inflammation markers.",
                reason=f"The records describe back pain symptoms ({_cite(back)}).",
                evidence=back,
            )
        )
    if hla:
        out.append(
            WorkupSuggestionRead(
                text="Consider reviewing the HLA-B27 result with the rest of the picture.",
                reason=f"An HLA-B27 result is in the records ({_cite(hla)}).",
                evidence=hla,
            )
        )
    elif back:
        out.append(
            WorkupSuggestionRead(
                text="Consider HLA-B27 testing.",
                reason=f"No HLA-B27 result is in the records, and back pain is ({_cite(back)}).",
                evidence=back,
            )
        )
    if imaging:
        out.append(
            WorkupSuggestionRead(
                text="Consider rheumatology review of the imaging.",
                reason=f"The imaging report shows findings worth a specialist look ({_cite(imaging)}).",
                evidence=imaging,
            )
        )
        out.append(
            WorkupSuggestionRead(
                text="Consider keeping current treatment unchanged until the imaging is reviewed.",
                reason="The suggested step is a review of the imaging, not a change of care.",
                evidence=imaging,
            )
        )
    elif back:
        out.append(
            WorkupSuggestionRead(
                text="Consider SI-joint MRI.",
                reason=f"Back pain is recorded ({_cite(back)}) and no SI-joint imaging is.",
                evidence=back,
            )
        )
    if uveitis or (back and tier in ("High", "Moderate") and not imaging):
        found = uveitis or back
        out.append(
            WorkupSuggestionRead(
                text="Consider a rheumatology referral.",
                reason=f"Records show {_cite(found)}.",
                evidence=found,
            )
        )
    return out
