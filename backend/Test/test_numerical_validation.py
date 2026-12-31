
from numerical_validation import validate_numerical_calculation


def test_missing_evidence_is_blocked():
    result = validate_numerical_calculation(
        "revenue_growth",
        current_value=120,
        previous_value=100,
    )

    assert result["valid"] is False
    assert result["reliability_score"] == 0
    assert result["status"] == "EVIDENCE_VALIDATION_REQUIRED"


def test_invalid_evidence_is_blocked():
    evidence = {
        "evidence_valid": False,
        "status": "LOW_EVIDENCE",
        "source_validation": [],
    }

    result = validate_numerical_calculation(
        "revenue_growth",
        evidence_validation=evidence,
        current_value=120,
        previous_value=100,
    )

    assert result["valid"] is False
    assert result["reliability_score"] == 0
    assert result["status"] == "EVIDENCE_NOT_VALID"


def test_unverified_input_source_is_blocked():
    source = {
        "source": "report.pdf",
        "page": 1,
        "source_verified": False,
        "is_fresh": True,
        "source_type_known": True,
        "source_credibility_score": 0.0,
        "freshness_score": 1.0,
    }

    evidence = {
        "evidence_valid": True,
        "status": "VALID",
        "source_validation": [source],
    }

    provenance = {
        "current_value": {
            "value": 120,
            "source": "report.pdf",
            "page": 1,
        },
        "previous_value": {
            "value": 100,
            "source": "report.pdf",
            "page": 1,
        },
    }

    result = validate_numerical_calculation(
        "revenue_growth",
        evidence_validation=evidence,
        input_provenance=provenance,
        current_value=120,
        previous_value=100,
    )

    assert result["valid"] is False
    assert result["reliability_score"] == 0
    assert result["status"] == "INPUT_SOURCE_NOT_VALIDATED"


def test_missing_input_provenance_is_blocked():
    source = {
        "source": "report.pdf",
        "page": 1,
        "source_verified": True,
        "is_fresh": True,
        "source_type_known": True,
        "source_credibility_score": 1.0,
        "freshness_score": 1.0,
    }

    evidence = {
        "evidence_valid": True,
        "status": "VALID",
        "source_validation": [source],
    }

    result = validate_numerical_calculation(
        "revenue_growth",
        evidence_validation=evidence,
        input_provenance={
            "current_value": {
                "value": 120,
                "source": "report.pdf",
                "page": 1,
            }
        },
        current_value=120,
        previous_value=100,
    )

    assert result["valid"] is False
    assert result["reliability_score"] == 0
    assert result["status"] == "INPUT_PROVENANCE_INCOMPLETE"

def test_missing_evidence_passages_are_blocked():
    source = {
        "source": "report.pdf",
        "page": 1,
        "source_verified": True,
        "is_fresh": True,
        "source_type_known": True,
        "source_credibility_score": 1.0,
        "freshness_score": 1.0,
    }

    evidence = {
        "evidence_valid": True,
        "status": "VALID",
        "source_validation": [source],
    }

    provenance = {
        "current_value": {
            "value": 120,
            "source": "report.pdf",
            "page": 1,
        },
        "previous_value": {
            "value": 100,
            "source": "report.pdf",
            "page": 1,
        },
    }

    result = validate_numerical_calculation(
        "revenue_growth",
        evidence_validation=evidence,
        evidence_results=[],
        input_provenance=provenance,
        current_value=120,
        previous_value=100,
    )

    assert result["valid"] is False
    assert result["reliability_score"] == 0
    assert result["status"] == "EVIDENCE_RESULTS_REQUIRED"

def test_input_value_missing_from_cited_passage_is_blocked():
    source = {
        "source": "report.pdf",
        "page": 1,
        "source_verified": True,
        "is_fresh": True,
        "source_type_known": True,
        "source_credibility_score": 1.0,
        "freshness_score": 1.0,
    }

    evidence = {
        "evidence_valid": True,
        "status": "VALID",
        "source_validation": [source],
    }

    provenance = {
        "current_value": {
            "value": 120,
            "source": "report.pdf",
            "page": 1,
        },
        "previous_value": {
            "value": 100,
            "source": "report.pdf",
            "page": 1,
        },
    }

    passages = [
        {
            "source": "report.pdf",
            "page": 1,
            "text": "Revenue was 120 crore.",
        }
    ]

    result = validate_numerical_calculation(
        "revenue_growth",
        evidence_validation=evidence,
        evidence_results=passages,
        input_provenance=provenance,
        current_value=120,
        previous_value=100,
    )

    assert result["valid"] is False
    assert result["reliability_score"] == 0
    assert result["status"] == "INPUT_VALUE_NOT_IN_EVIDENCE"

def test_validated_inputs_in_matching_passage_allow_calculation():
    source = {
        "source": "report.pdf",
        "page": 1,
        "source_verified": True,
        "is_fresh": True,
        "source_type_known": True,
        "source_credibility_score": 1.0,
        "freshness_score": 1.0,
    }

    evidence = {
        "evidence_valid": True,
        "status": "VALID",
        "source_validation": [source],
    }

    passages = [
        {
            "source": "report.pdf",
            "page": 1,
            "text": (
                "Revenue was 100 crore in FY2024 "
                "and 120 crore in FY2025."
            ),
        }
    ]

    provenance = {
        "current_value": {
            "value": 120,
            "source": "report.pdf",
            "page": 1,
        },
        "previous_value": {
            "value": 100,
            "source": "report.pdf",
            "page": 1,
        },
    }

    result = validate_numerical_calculation(
        "revenue_growth",
        evidence_validation=evidence,
        evidence_results=passages,
        input_provenance=provenance,
        financial_context={"company": "Example Corp", "financial_year": "FY2025", "scope": "consolidated"},
        current_value=120,
        previous_value=100,
    )

    assert result["valid"] is True
    assert result["status"] == "VALID"
    assert result["calculation"] is not None
def test_missing_financial_context_is_blocked():
    source = {
        "source": "report.pdf",
        "page": 1,
        "source_verified": True,
        "is_fresh": True,
        "source_type_known": True,
        "source_credibility_score": 1.0,
        "freshness_score": 1.0,
    }

    evidence = {
        "evidence_valid": True,
        "status": "VALID",
        "source_validation": [source],
    }

    passages = [
        {
            "source": "report.pdf",
            "page": 1,
            "text": "Revenue was 100 crore and later 120 crore.",
        }
    ]

    provenance = {
        "current_value": {
            "value": 120,
            "source": "report.pdf",
            "page": 1,
        },
        "previous_value": {
            "value": 100,
            "source": "report.pdf",
            "page": 1,
        },
    }

    result = validate_numerical_calculation(
        "revenue_growth",
        evidence_validation=evidence,
        evidence_results=passages,
        input_provenance=provenance,
        current_value=120,
        previous_value=100,
    )

    assert result["valid"] is False
    assert result["reliability_score"] == 0
    assert result["status"] == "NUMERICAL_CONTEXT_REQUIRED"
