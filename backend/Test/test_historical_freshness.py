from datetime import date

import rag.evidence_validator as validator_module
from rag.evidence_validator import validate_evidence


REFERENCE_DATE = date(2026, 12, 30)


def make_evidence(**overrides):
    """Create verified historical evidence for repeatable tests."""
    evidence = {
        "source": "Reliance Industries Annual Report",
        "page": 127,
        "date": "2025-03-31",
        "financial_year": "FY2024-25",
        "verification_status": "verified",
        "text": "Revenue from operations was 980136 crore.",
    }
    evidence.update(overrides)
    return evidence


def validate(evidence, requested_year="FY2024-25", **kwargs):
    """Run validation with a fixed date and a 12-month freshness window."""
    return validate_evidence(
        evidence_results=evidence,
        reference_date=REFERENCE_DATE,
        freshness_period_months=12,
        requested_financial_year=requested_year,
        **kwargs,
    )


def test_matching_historical_year_can_pass_freshness_gate():
    result = validate([make_evidence()])

    # The report is older than the 12-month freshness window.
    assert result["source_validation"][0]["is_fresh"] is False

    # Matching the explicitly requested financial year permits validation.
    assert result["evidence_valid"] is True
    assert result["status"] == "VALID"


def test_wrong_requested_year_does_not_bypass_freshness():
    result = validate(
        [make_evidence()],
        requested_year="FY2023-24",
    )

    assert result["source_validation"][0]["is_fresh"] is False
    assert result["evidence_valid"] is False
    assert result["status"] == "LOW_EVIDENCE"


def test_missing_financial_year_does_not_bypass_freshness():
    result = validate([
        make_evidence(financial_year=None)
    ])

    assert result["source_validation"][0]["is_fresh"] is False
    assert result["evidence_valid"] is False
    assert result["status"] == "LOW_EVIDENCE"


def test_unverified_source_remains_blocked():
    result = validate([
        make_evidence(verification_status="unverified")
    ])

    assert result["evidence_valid"] is False
    assert result["status"] == "UNVERIFIED_SOURCE"


def test_claim_period_mismatch_remains_blocked():
    evidence = [
        make_evidence(
            text=(
                "Revenue from operations for FY2024-25 "
                "was 980136 crore."
            )
        )
    ]

    result = validate(
        evidence,
        claim=(
            "Reliance revenue from operations was "
            "980136 crore for FY2023-24."
        ),
    )

    assert result["evidence_valid"] is False
    assert result["status"] == "INSUFFICIENT_SUPPORT"
    assert result["claim_support"]["status"] == "PERIOD_MISMATCH"


def test_conflicting_evidence_remains_blocked(monkeypatch):
    # Isolate the final decision gate from the conflict detector's
    # separate parsing logic.
    def report_conflict(evidence_results, metric):
        return {
            "has_conflict": True,
            "status": "CONFLICTING_EVIDENCE",
            "values": [980136, 920000],
            "conflicting_evidence": [],
        }

    monkeypatch.setattr(
        validator_module,
        "detect_evidence_conflicts",
        report_conflict,
    )

    evidence = [
        make_evidence(text="Revenue was 980136 crore."),
        make_evidence(text="Revenue was 920000 crore."),
    ]

    result = validate(evidence, metric="revenue")

    assert result["evidence_valid"] is False
    assert result["status"] == "CONFLICTING_EVIDENCE"