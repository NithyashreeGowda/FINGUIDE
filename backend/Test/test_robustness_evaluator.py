from robustness_evaluator import evaluate_representation_robustness


def test_identical_decisions_have_full_robustness():
    outcomes = [{"decision": "BUY"}, {"decision": "BUY"}, {"decision": "BUY"}]
    assert evaluate_representation_robustness(outcomes) == 100.0


def test_disagreement_reduces_robustness():
    outcomes = [{"decision": "BUY"}, {"decision": "BUY"}, {"decision": "HOLD"}]
    assert evaluate_representation_robustness(outcomes) == round(200 / 3, 2)


def test_insufficient_or_invalid_outcomes_return_none():
    assert evaluate_representation_robustness([]) is None
    assert evaluate_representation_robustness([{"decision": "BUY"}]) is None
    assert evaluate_representation_robustness([{"decision": "BUY"}, {}]) is None
