from decision_engine import evaluate_decision


def test_decision_blocks_when_numerical_validation_is_not_checked():
    decision = evaluate_decision(
        profile={},
        evidence_validation={"evidence_valid": True, "status": "VALID", "source_validation": []},
        numerical_validation={"valid": False, "reliability_score": 0, "status": "NOT_CHECKED"},
        robustness_score=None,
    )
    assert decision["allow_llm"] is False
    assert decision["status"] != "READY"


def test_decision_blocks_when_robustness_is_missing():
    decision = evaluate_decision(
        profile={},
        evidence_validation={"evidence_valid": True, "status": "VALID", "source_validation": []},
        numerical_validation={"valid": True, "reliability_score": 100, "status": "VALID"},
        robustness_score=None,
    )
    assert decision["allow_llm"] is False
    assert decision["status"] != "READY"
