import pytest

from app.synthetic_guard import check_synthetic_only


def test_ac059_accepts_settings_without_live_systems():
    check_synthetic_only({"DATABASE_URL": "x", "EHR_BASE_URL": ""})


@pytest.mark.parametrize("name", ["EHR_BASE_URL", "PAYER_API_URL", "HEALTH_PORTAL_URL"])
def test_ac059_rejects_a_live_system_setting(name):
    with pytest.raises(RuntimeError, match=name):
        check_synthetic_only({name: "https://example.org"})
