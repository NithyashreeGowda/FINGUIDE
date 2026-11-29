
import pytest

from rag.financial_calculator import (
    calculate_growth,
    calculate_margin,
    calculate_cagr,
    calculate_current_ratio,
    calculate_debt_to_equity,
    calculate_eps,
    calculate_free_cash_flow,
    calculate_metric,
)


# 1. Zero numerator should produce zero result
def test_zero_profit_margin():
    result = calculate_margin(0, 100)
    assert result["result"] == 0.0


# 2. Negative revenue should not crash the calculation
def test_negative_revenue_margin():
    result = calculate_margin(25, -100)
    assert result["result"] == pytest.approx(-25.0)


# 3. Negative equity should be handled safely
def test_negative_equity_debt_ratio():
    result = calculate_debt_to_equity(100, -50)
    assert result["result"] == pytest.approx(-2.0)


# 4. Zero current assets should produce zero ratio
def test_zero_current_assets():
    result = calculate_current_ratio(0, 100)
    assert result["result"] == 0.0


# 5. Zero shares should be rejected
def test_zero_shares_rejected():
    with pytest.raises(ValueError):
        calculate_eps(1000, 0)


# 6. Negative starting value should be rejected for CAGR
def test_negative_cagr_start_value():
    with pytest.raises(ValueError):
        calculate_cagr(-100, 121, 2)


# 7. Invalid period should be rejected
@pytest.mark.parametrize("years", [0, -1])
def test_invalid_cagr_period(years):
    with pytest.raises(ValueError):
        calculate_cagr(100, 121, years)


# 8. Unsupported financial metric should be rejected
def test_unsupported_metric_rejected():
    with pytest.raises(ValueError):
        calculate_metric("unknown_metric")


# 9. Invalid metric name type should be handled
def test_invalid_metric_name_rejected():
    with pytest.raises((AttributeError, ValueError)):
        calculate_metric(None)


# 10. Very large financial values should not crash
def test_large_free_cash_flow_values():
    result = calculate_free_cash_flow(1e100, 5e99)
    assert result["result"] == pytest.approx(5e99)
