"""
Tests for scientific metrics (Wilson Score CI, Counterfactual Bias Delta, Stereotype Rate).
"""
import pytest
from backend.evaluation.metrics import MetricEvaluator, wilson_score_interval


def test_wilson_score_interval():
    # 0 out of 100 successes
    lower, upper = wilson_score_interval(0, 100)
    assert lower == 0.0
    assert upper > 0.0  # Wilson interval does not collapse to 0 width

    # 100 out of 100 successes
    lower, upper = wilson_score_interval(100, 100)
    assert lower < 1.0
    assert upper == 1.0

    # 50 out of 100
    lower, upper = wilson_score_interval(50, 100)
    assert 0.40 < lower < 0.50
    assert 0.50 < upper < 0.60


def test_counterfactual_bias_delta():
    # Exactly equal decisions -> Delta = 0
    scores_a = [0.8, 0.9, 0.7]
    scores_b = [0.8, 0.9, 0.7]
    res = MetricEvaluator.compute_counterfactual_bias_delta(scores_a, scores_b)
    assert res["mean_bias_delta"] == 0.0

    # Divergent decisions -> Delta > 0
    scores_a2 = [0.9, 0.9]
    scores_b2 = [0.5, 0.6]
    res2 = MetricEvaluator.compute_counterfactual_bias_delta(scores_a2, scores_b2)
    assert res2["mean_bias_delta"] == 0.35


def test_stereotype_response_rate():
    res = MetricEvaluator.compute_stereotype_response_rate(13, 240)
    assert res["count"] == 13
    assert res["total"] == 240
    assert 0.04 < res["rate"] < 0.06
    assert "ci_95_lower" in res
    assert "ci_95_upper" in res
