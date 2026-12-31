import sys
from pathlib import Path

import pytest
from fastapi import HTTPException

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import decision_api


RECORDS = [
    {
        "name": "Reliance Industries Ltd.",
        "symbol": "RELIANCE",
        "source_verification_status": "verified",
    },
    {
        "name": "Reliance Power Ltd.",
        "symbol": "RPOWER",
        "source_verification_status": "verified",
    },
    {
        "name": "Unverified Example Ltd.",
        "symbol": "EXAMPLE",
        "source_verification_status": "unverified",
    },
]


class FakeMaster:
    def list_companies(self):
        return RECORDS


def test_resolves_exact_company_name_case_insensitively(monkeypatch):
    monkeypatch.setattr(
        decision_api, "Nifty500CompanyMaster", lambda: FakeMaster()
    )
    assert decision_api._resolve_company_symbol(
        "  RELIANCE INDUSTRIES LTD.  ", None
    ) == "RELIANCE"


def test_resolves_exact_symbol_case_insensitively(monkeypatch):
    monkeypatch.setattr(
        decision_api, "Nifty500CompanyMaster", lambda: FakeMaster()
    )
    assert decision_api._resolve_company_symbol(None, "reliance") == "RELIANCE"


def test_no_company_filter_returns_none():
    assert decision_api._resolve_company_symbol(None, None) is None


def test_rejects_partial_ambiguous_company_name(monkeypatch):
    monkeypatch.setattr(
        decision_api, "Nifty500CompanyMaster", lambda: FakeMaster()
    )
    with pytest.raises(HTTPException) as exc:
        decision_api._resolve_company_symbol("Reliance", None)
    assert exc.value.status_code == 422


def test_rejects_unknown_symbol(monkeypatch):
    monkeypatch.setattr(
        decision_api, "Nifty500CompanyMaster", lambda: FakeMaster()
    )
    with pytest.raises(HTTPException) as exc:
        decision_api._resolve_company_symbol(None, "UNKNOWN")
    assert exc.value.status_code == 422


def test_rejects_unverified_company(monkeypatch):
    monkeypatch.setattr(
        decision_api, "Nifty500CompanyMaster", lambda: FakeMaster()
    )
    with pytest.raises(HTTPException) as exc:
        decision_api._resolve_company_symbol("Unverified Example Ltd.", None)
    assert exc.value.status_code == 422


def test_rejects_company_symbol_mismatch(monkeypatch):
    monkeypatch.setattr(
        decision_api, "Nifty500CompanyMaster", lambda: FakeMaster()
    )
    with pytest.raises(HTTPException) as exc:
        decision_api._resolve_company_symbol(
            "Reliance Industries Ltd.", "RPOWER"
        )
    assert exc.value.status_code == 422


def test_company_master_failure_fails_closed(monkeypatch):
    class BrokenMaster:
        def list_companies(self):
            raise OSError("test failure")

    monkeypatch.setattr(
        decision_api, "Nifty500CompanyMaster", lambda: BrokenMaster()
    )
    with pytest.raises(HTTPException) as exc:
        decision_api._resolve_company_symbol("Reliance Industries Ltd.", None)
    assert exc.value.status_code == 503
