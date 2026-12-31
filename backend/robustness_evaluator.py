"""Deterministic representation robustness evaluation.

Proposed policy: score consistency across equivalent representations.
This score is not a substitute for evidence or numerical validation.
"""

from math import isfinite


def evaluate_representation_robustness(outcomes):
    """Return a 0-100 consistency score, or None when evidence is insufficient.

    outcomes must be at least two independently evaluated results for
    equivalent representations of the same inputs. Each result must contain
    a non-empty decision label in its "decision" field.
    """
    if not isinstance(outcomes, (list, tuple)) or len(outcomes) < 2:
        return None

    decisions = []
    for outcome in outcomes:
        if not isinstance(outcome, dict):
            return None
        decision = outcome.get("decision")
        if not isinstance(decision, str) or not decision.strip():
            return None
        decisions.append(decision.strip().casefold())

    score = 100.0 * max(decisions.count(label) for label in set(decisions)) / len(decisions)
    score = round(score, 2)
    return score if isfinite(score) else None
