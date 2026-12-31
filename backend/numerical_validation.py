
"""Evidence-linked numerical validation for FinGuide decisions."""

import math
import re
from typing import Any

from rag.financial_calculator import calculate_metric

def _number_appears_in_text(value: float, text: str) -> bool:
    """Check whether a numeric value appears in an evidence passage."""
    if not isinstance(text, str) or not text.strip():
        return False

    for match in re.finditer(
        r"(?<![\w.])-?\d[\d,]*(?:\.\d+)?",
        text,
    ):
        try:
            candidate = float(match.group(0).replace(",", ""))
        except (TypeError, ValueError, OverflowError):
            continue

        if math.isfinite(candidate) and candidate == value:
            return True

    return False



def validate_numerical_calculation(
    metric: str,
    *,
    evidence_validation: dict | None = None,
    evidence_results: list[dict] | None = None,
    input_provenance: dict | None = None,
    financial_context: dict | None = None,
    **inputs: Any,
) -> dict:
    """Validate a calculation and require provenance for every input.

    input_provenance maps each calculator input name to:
        {
            "value": the value used by the calculator,
            "source": the evidence source,
            "page": the evidence page,
        }

    A successful calculation alone is not sufficient to pass validation.
    """
    def blocked(status: str, error: str | None = None) -> dict:
        result = {
            "valid": False,
            "reliability_score": 0,
            "status": status,
            "calculation": None,
        }
        if error:
            result["error"] = error
        return result

    # Require a successful overall evidence-validation result.
    if not isinstance(evidence_validation, dict):
        return blocked("EVIDENCE_VALIDATION_REQUIRED")

    if (
        evidence_validation.get("evidence_valid") is not True
        or evidence_validation.get("status") != "VALID"
    ):
        return blocked("EVIDENCE_NOT_VALID")

    source_validation = evidence_validation.get("source_validation")
    if not isinstance(source_validation, list) or not source_validation:
        return blocked("SOURCE_VALIDATION_MISSING")

    if not isinstance(input_provenance, dict) or not inputs:
        return blocked("INPUT_PROVENANCE_REQUIRED")

    # Every calculator input must have matching, validated provenance.
    if set(input_provenance) != set(inputs):
        return blocked("INPUT_PROVENANCE_INCOMPLETE")
        

    used_sources = []


    for input_name, input_value in inputs.items():
        provenance = input_provenance.get(input_name)

        if not isinstance(provenance, dict):
            return blocked("INVALID_INPUT_PROVENANCE")

        try:
            supplied_value = float(input_value)
            recorded_value = float(provenance.get("value"))
        except (TypeError, ValueError, OverflowError):
            return blocked("INPUT_VALUE_MISMATCH")

        if (
            isinstance(input_value, bool)
            or not math.isfinite(supplied_value)
            or not math.isfinite(recorded_value)
            or supplied_value != recorded_value
        ):
            return blocked("INPUT_VALUE_MISMATCH")

        source = provenance.get("source")
        page = provenance.get("page")

        if not isinstance(source, str) or not source.strip():
            return blocked("INPUT_SOURCE_MISSING")

        if isinstance(page, bool) or not isinstance(page, int) or page < 1:
            return blocked("INPUT_PAGE_MISSING")

        matching_sources = [
            item
            for item in source_validation
            if isinstance(item, dict)
            and item.get("source") == source
            and item.get("page") == page
            and item.get("source_verified") is True
            and item.get("is_fresh") is True
            and item.get("source_type_known") is True
        ]

        
        if not matching_sources:
            return blocked("INPUT_SOURCE_NOT_VALIDATED")

        # Require the cited source and page to exist in retrieved evidence.
        if not isinstance(evidence_results, list) or not evidence_results:
            return blocked("EVIDENCE_RESULTS_REQUIRED")

        matching_passages = [
            item
            for item in evidence_results
            if isinstance(item, dict)
            and item.get("source") == source
            and item.get("page") == page
            and isinstance(item.get("text"), str)
            and item.get("text").strip()
        ]

        if not matching_passages:
            return blocked("INPUT_EVIDENCE_PASSAGE_NOT_FOUND")

        # Require the input value to appear in its cited passage.
        if not any(
            _number_appears_in_text(supplied_value, item["text"])
            for item in matching_passages
        ):
            return blocked("INPUT_VALUE_NOT_IN_EVIDENCE")
        used_sources.extend(matching_sources)
    
    required_context_fields = {"company", "financial_year", "scope"}

    if not isinstance(financial_context, dict):
        return blocked("NUMERICAL_CONTEXT_REQUIRED")

    if not required_context_fields.issubset(financial_context):
        return blocked("NUMERICAL_CONTEXT_REQUIRED")

    if any(
        not isinstance(financial_context.get(field), str)
        or not financial_context[field].strip()
        for field in required_context_fields
    ):
        return blocked("NUMERICAL_CONTEXT_REQUIRED")
    # Run the calculator only after the provenance checks pass.
    try:
        calculation = calculate_metric(metric, **inputs)
        value = calculation.get("result")

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            return blocked("INVALID_RESULT")

    except (ValueError, TypeError, ArithmeticError) as exc:
        return blocked("CALCULATION_FAILED", str(exc))

    # Score conservatively using the weakest source supporting an input.
    reliability_score = round(
        100
        * min(
            min(
                float(source.get("source_credibility_score", 0)),
                float(source.get("freshness_score", 0)),
            )
            for source in used_sources
        )
    )

    return {
        "valid": True,
        "reliability_score": max(0, min(100, reliability_score)),
        "status": "VALID",
        "calculation": calculation,
    }
