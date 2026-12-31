
from decision_engine import evaluate_decision


def test_missing_information_blocks_llm():
    result = evaluate_decision(
        profile={},
        evidence_validation={"evidence_valid": True},
        numerical_validation={
            "valid": True,
            "reliability_score": 100,
        },
        robustness_score=100,
    )

    assert result["status"] == "NEEDS_INFORMATION"
    assert result["allow_llm"] is False
    assert len(result["missing_fields"]) > 0


def test_conflicting_context_blocks_llm():
    profile = {
        "age": 30,
        "income": 50000,
        "monthly_expenses": 20000,
        "investment_amount": 10000,
        "investment_horizon": 5,
        "financial_goal": "capital_preservation",
        "risk_preference": "aggressive",
        "risk_capacity": "high",
        "existing_investments": "none",
        "liquidity_requirement": "low",
        "liabilities": "none",
    }

    result = evaluate_decision(
        profile=profile,
        evidence_validation={"evidence_valid": True},
        numerical_validation={
            "valid": True,
            "reliability_score": 100,
        },
        robustness_score=100,
    )

    assert result["status"] == "CONFLICTING_CONTEXT"
    assert result["allow_llm"] is False


def test_invalid_evidence_blocks_llm():
    profile = {
        "age": 30,
        "income": 50000,
        "monthly_expenses": 20000,
        "investment_amount": 10000,
        "investment_horizon": 5,
        "financial_goal": "growth",
        "risk_preference": "moderate",
        "risk_capacity": "high",
        "existing_investments": "none",
        "liquidity_requirement": "low",
        "liabilities": "none",
    }

    result = evaluate_decision(
        profile=profile,
        evidence_validation={
            "evidence_valid": False,
            "status": "LOW_EVIDENCE",
        },
        numerical_validation={
            "valid": True,
            "reliability_score": 100,
        },
        robustness_score=100,
    )

    assert result["status"] == "LOW_EVIDENCE"
    assert result["allow_llm"] is False


def test_failed_numerical_validation_blocks_llm():
    profile = {
        "age": 30,
        "income": 50000,
        "monthly_expenses": 20000,
        "investment_amount": 10000,
        "investment_horizon": 5,
        "financial_goal": "growth",
        "risk_preference": "moderate",
        "risk_capacity": "high",
        "existing_investments": "none",
        "liquidity_requirement": "low",
        "liabilities": "none",
    }

    result = evaluate_decision(
        profile=profile,
        evidence_validation={"evidence_valid": True},
        numerical_validation={
            "valid": False,
            "reliability_score": 0,
        },
        robustness_score=100,
    )

    assert result["status"] == "ABSTAIN_REVIEW"
    assert result["allow_llm"] is False


def test_failed_numerical_validation_blocks_llm():
    profile = {
        "age": 30,
        "income": 50000,
        "monthly_expenses": 20000,
        "investment_amount": 10000,
        "investment_horizon": 5,
        "financial_goal": "growth",
        "risk_preference": "moderate",
        "risk_capacity": "high",
        "existing_investments": "none",
        "liquidity_requirement": "low",
        "liabilities": "none",
    }

    result = evaluate_decision(
        profile=profile,
        evidence_validation={"evidence_valid": True},
        numerical_validation={
            "valid": False,
            "reliability_score": 0,
        },
        robustness_score=100,
    )

    assert result["status"] == "ABSTAIN_REVIEW"
    assert result["allow_llm"] is False



def test_low_robustness_blocks_llm():
    profile = {
        "age": 30,
        "income": 50000,
        "monthly_expenses": 20000,
        "investment_amount": 10000,
        "investment_horizon": 5,
        "financial_goal": "growth",
        "risk_preference": "moderate",
        "risk_capacity": "high",
        "existing_investments": "none",
        "liquidity_requirement": "low",
        "liabilities": "none",
    }

    result = evaluate_decision(
        profile=profile,
        evidence_validation={"evidence_valid": True},
        numerical_validation={
            "valid": True,
            "reliability_score": 100,
        },
        robustness_score=40,
    )

    assert result["status"] == "LOW_ROBUSTNESS"
    assert result["allow_llm"] is False


def test_valid_inputs_allow_llm():
    profile = {
        "age": 30,
        "income": 50000,
        "monthly_expenses": 20000,
        "investment_amount": 10000,
        "investment_horizon": 5,
        "financial_goal": "growth",
        "risk_preference": "moderate",
        "risk_capacity": "high",
        "existing_investments": "none",
        "liquidity_requirement": "low",
        "liabilities": "none",
    }

    result = evaluate_decision(
        profile=profile,
        evidence_validation={
            "evidence_valid": True,
            "source_validation": [
                {
                    "source_credibility_score": 1.0,
                    "freshness_score": 1.0,
                }
            ],
        },
        numerical_validation={
            "valid": True,
            "reliability_score": 100,
        },
        robustness_score=100,
    )

    assert result["status"] == "READY"
    assert result["allow_llm"] is True

if __name__ == "__main__":
    test_missing_information_blocks_llm()
    print("PASS: Missing information correctly blocks the LLM.")

    test_conflicting_context_blocks_llm()
    print("PASS: Conflicting context correctly blocks the LLM.")

    test_invalid_evidence_blocks_llm()
    print("PASS: Invalid evidence correctly blocks the LLM.")

    test_failed_numerical_validation_blocks_llm()
    print("PASS: Failed numerical validation correctly blocks the LLM.")


    test_low_robustness_blocks_llm()
    print("PASS: Low robustness correctly blocks the LLM.")

    
    test_valid_inputs_allow_llm()
    print("PASS: Valid inputs correctly allow the LLM.")
