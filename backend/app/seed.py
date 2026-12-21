"""The users every environment starts with, made from settings, never from literals.

- The first admin, from BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD. The platform
  sets both on every deployed app and every E2E run.
- One normal user for the smoke check, from SMOKE_TEST_EMAIL and SMOKE_TEST_PASSWORD.

Idempotent: a user whose email exists is left as it is, and a pair that is not set seeds
nothing. Runs at startup (app/main.py) and on demand: `python -m app.seed`.
"""

import json
import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import ADMIN_ROLE, USER_ROLE, ensure_user
from app.claims_loader import load_persona_claims
from app.database import SessionLocal
from app.fhir.loader import REJECTED, _record_run, load_persona_bundle
from app.models import ClaimLine, Patient
from app.personas.loader import load_personas


@dataclass(frozen=True)
class SeedUser:
    email_setting: str
    password_setting: str
    role: str


SEED_USERS = (
    SeedUser("BOOTSTRAP_ADMIN_EMAIL", "BOOTSTRAP_ADMIN_PASSWORD", ADMIN_ROLE),
    SeedUser("SMOKE_TEST_EMAIL", "SMOKE_TEST_PASSWORD", USER_ROLE),
)


def seed(session: Session, settings: Mapping[str, str] | None = None) -> int:
    """Create each configured user that does not exist yet. Returns how many were made."""
    values = os.environ if settings is None else settings
    created = 0
    for user in SEED_USERS:
        email = values.get(user.email_setting, "").strip()
        password = values.get(user.password_setting, "")
        if email and password:
            created += ensure_user(session, email=email, password=password, role=user.role)
    return created


PERSONA_BUNDLE_DIR = Path(__file__).resolve().parent / "data" / "fhir"


def seed_personas(session: Session, directory: Path = PERSONA_BUNDLE_DIR) -> int:
    """Load each persona bundle (<persona_id>.json) not loaded yet. A bad bundle is
    recorded as a rejected load_run and skipped. Returns how many were loaded."""
    if not directory.is_dir():
        return 0
    loaded = 0
    for path in sorted(directory.glob("*.json")):
        persona_id = path.stem
        if session.scalar(select(Patient).where(Patient.persona_id == persona_id)):
            continue
        try:
            bundle = json.loads(path.read_text(encoding="utf-8"))
            load_persona_bundle(session, persona_id, bundle, path.name)
            loaded += 1
        except json.JSONDecodeError as error:
            _record_run(session, persona_id, REJECTED, [f"Not valid JSON: {error}"])
        except Exception:  # noqa: BLE001 - the load_run holds the reason
            continue
    return loaded


PERSONA_CLAIMS_DIR = Path(__file__).resolve().parent / "data" / "claims"


def seed_claims(session: Session, directory: Path = PERSONA_CLAIMS_DIR) -> int:
    """Load each <persona_id>.csv of claims whose patient is loaded and has no claims yet."""
    if not directory.is_dir():
        return 0
    loaded = 0
    for path in sorted(directory.glob("*.csv")):
        patient = session.scalar(select(Patient).where(Patient.persona_id == path.stem))
        if patient is None or session.scalar(
            select(ClaimLine.id).where(ClaimLine.patient_id == patient.id).limit(1)
        ):
            continue
        load_persona_claims(session, path.stem, path.read_text(encoding="utf-8"), path.name)
        loaded += 1
    return loaded


def seed_from_env() -> int:
    with SessionLocal() as session:
        created = seed(session)
        seed_personas(session)
        seed_claims(session)
        load_personas(session)
        session.commit()
    return created


if __name__ == "__main__":
    print(f"Seeded {seed_from_env()} new user(s).")
