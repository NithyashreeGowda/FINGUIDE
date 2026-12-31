import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from rag.evidence_validator import calculate_claim_support


def test_fy_prefix_and_spacing_are_normalized():
    result = calculate_claim_support(
        claim=(
            "Reliance revenue from operations was "
            "980136 crore for FY2024-25."
        ),
        evidence_text=(
            "Revenue from operations for 2024-25 "
            "was 980136 crore."
        ),
    )

    assert result["claim_supported"] is True
    assert result["status"] == "SUPPORTED"
    assert result["claim_support_score"] == 1.0
    assert result["matched_dates"]


def test_different_financial_year_is_rejected():
    result = calculate_claim_support(
        claim=(
            "Reliance revenue from operations was "
            "980136 crore for FY2023-24."
        ),
        evidence_text=(
            "Revenue from operations for FY2024-25 "
            "was 980136 crore."
        ),
    )

    assert result["claim_supported"] is False
    assert result["status"] == "PERIOD_MISMATCH"
    assert result["claim_support_score"] <= 0.49


def test_full_year_and_short_year_are_equivalent():
    result = calculate_claim_support(
        claim=(
            "Reliance revenue from operations was "
            "980136 crore for 2024-2025."
        ),
        evidence_text=(
            "Revenue from operations for FY 2024-25 "
            "was 980136 crore."
        ),
    )

    assert result["claim_supported"] is True
    assert result["status"] == "SUPPORTED"