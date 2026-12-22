"""Startup guard: the product is synthetic-only, so no setting may point to a live EHR,
payer or health portal."""

import os
from collections.abc import Mapping

LIVE_SYSTEM_MARKERS = ("EHR", "PAYER", "PORTAL", "FHIR_SERVER", "FHIR_BASE")


def check_synthetic_only(settings: Mapping[str, str] | None = None) -> None:
    """Raise RuntimeError naming each setting that is set and points to a live system."""
    values = os.environ if settings is None else settings
    found = sorted(
        name
        for name, value in values.items()
        if value.strip() and any(marker in name.upper() for marker in LIVE_SYSTEM_MARKERS)
    )
    if found:
        raise RuntimeError(
            "This product holds synthetic data only; remove the live EHR, payer or portal "
            "setting(s): " + ", ".join(found)
        )
