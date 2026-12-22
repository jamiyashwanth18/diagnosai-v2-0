"""The 'what we need' list shown for a patient whose history is too short."""

INSUFFICIENT = "Insufficient history"

NEEDS = (
    "Patient intake",
    "Older records (more than 12 months back)",
)


def what_we_need(tier: str) -> list[str]:
    """Items that would let the engine assess the patient; empty for any other tier."""
    return list(NEEDS) if tier == INSUFFICIENT else []
