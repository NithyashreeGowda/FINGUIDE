
"""Decision engine for the FinGuide application.

Combines context, evidence, numerical, and robustness checks.
LLM generation is allowed only when all required gates pass.
"""

from context_validator import completeness, validate_context


# Provisional weights from the project report.
DEFAULT_WEIGHTS = {
    "context_completeness": 0.20,
    "context_consistency": 0.20,
    "evidence_quality": 0.20,
    "temporal_validity": 0.15,
    "numerical_reliability": 0.15,
    "representation_robustness": 0.10,
}

DEFAULT_THRESHOLDS = {
    "minimum_readiness_score": 70.0,
    "minimum_robustness_score": 70.0,
}


def _score(value, name):
    """Validate a score on a 0-100 scale."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number from 0 to 100.")

    if not 0 <= value <= 100:
        raise ValueError(f"{name} must be from 0 to 100.")

    return float(value)


def _evidence_scores(evidence_validation):
    """Calculate evidence-quality and freshness scores."""
    sources = evidence_validation.get("source_validation", [])

    if not sources:
        return 0.0, 0.0

    quality_scores = []
    freshness_scores = []

    for source in sources:
        quality = source.get("source_credibility_score", 0)
        freshness = source.get("freshness_score", 0)

        quality_scores.append(
            _score(quality * 100, "source credibility")
        )
        freshness_scores.append(
            _score(freshness * 100, "freshness")
        )

    evidence_quality = sum(quality_scores) / len(quality_scores)
    temporal_validity = sum(freshness_scores) / len(freshness_scores)

    return evidence_quality, temporal_validity


def evaluate_decision(
    profile,
    evidence_validation,
    numerical_validation,
    robustness_score,
    weights=None,
    thresholds=None,
):
    """Evaluate readiness and determine whether the LLM may proceed."""

    weights = dict(DEFAULT_WEIGHTS if weights is None else weights)
    thresholds = dict(
        DEFAULT_THRESHOLDS if thresholds is None else thresholds
    )

    if set(weights) != set(DEFAULT_WEIGHTS):
        raise ValueError("Weights must contain all six readiness dimensions.")

    for name, weight in weights.items():
        if isinstance(weight, bool) or not isinstance(weight, (int, float)):
            raise ValueError(f"Weight '{name}' must be numeric.")
        if weight < 0:
            raise ValueError(f"Weight '{name}' cannot be negative.")

    if abs(sum(weights.values()) - 1.0) > 1e-9:
        raise ValueError("Readiness weights must sum to 1.0.")

    minimum_score = _score(
        thresholds.get("minimum_readiness_score", 70),
        "minimum readiness score",
    )
    minimum_robustness = _score(
        thresholds.get("minimum_robustness_score", 70),
        "minimum robustness score",
    )

    # Person 1: check profile completeness and contradictions.
    context_result = validate_context(profile or {})
    context_score = float(completeness(profile or {}))

    context_consistency = (
        0.0
        if context_result["status"] == "CONFLICTING_CONTEXT"
        else 100.0
    )

    # Person 2: use the existing evidence validator's output.
    evidence_validation = evidence_validation or {}
    evidence_quality, temporal_validity = _evidence_scores(
        evidence_validation
    )

    # Person 3: consume independently validated numerical results.
    numerical_validation = numerical_validation or {}
    numerical_ok = numerical_validation.get("valid") is True

    numerical_reliability = _score(
        numerical_validation.get("reliability_score", 100 if numerical_ok else 0),
        "numerical reliability",
    )

    # Person 3: consume the representation stability score.
    robustness = (
        0.0
        if robustness_score is None
        else _score(robustness_score, "robustness score")
    )

    dimensions = {
        "context_completeness": context_score,
        "context_consistency": context_consistency,
        "evidence_quality": evidence_quality,
        "temporal_validity": temporal_validity,
        "numerical_reliability": numerical_reliability,
        "representation_robustness": robustness,
    }

    readiness_score = round(
        sum(weights[name] * dimensions[name] for name in weights),
        2,
    )

    # Hard gates take precedence over the weighted score.
    status = "READY"
    reasons = []

    if context_result["status"] == "NEEDS_INFORMATION":
        status = "NEEDS_INFORMATION"
        reasons.append(context_result["message"])

    elif context_result["status"] == "CONFLICTING_CONTEXT":
        status = "CONFLICTING_CONTEXT"
        reasons.append(context_result["message"])

    elif evidence_validation.get("evidence_valid") is not True:
        status = "LOW_EVIDENCE"
        reasons.append(
            "Evidence is missing or did not pass validation: "
            + str(evidence_validation.get("status", "UNKNOWN"))
        )

    elif not numerical_ok:
        status = "ABSTAIN_REVIEW"
        reasons.append("Numerical validation has not passed.")

    elif (
        robustness_score is None
        or robustness < minimum_robustness
    ):
        status = "LOW_ROBUSTNESS"
        reasons.append(
            "Recommendation stability is missing or below the required threshold."
        )

    elif readiness_score < minimum_score:
        status = "ABSTAIN_REVIEW"
        reasons.append(
            "The readiness score is below the configured threshold."
        )

    else:
        reasons.append("All configured decision gates passed.")

    return {
        "status": status,
        "readiness_score": readiness_score,
        "dimensions": dimensions,
        "reasons": reasons,
        "missing_fields": context_result.get("missing_fields", []),
        "conflicts": context_result.get("conflicts", []),
        "allow_llm": status == "READY",
    }
