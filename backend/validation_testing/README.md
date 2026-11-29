# Financial Variable Validation, Formula Verification and Robustness Testing

## Project
**FINGUIDE – Intelligent AI Financial Advisor for Context-Aware, Risk-Aware and Evidence-Grounded Investment Decision Support**

## Individual Contribution
My contribution focuses on validating financial variables, verifying financial formulas, testing numerical accuracy, and checking the robustness of the FINGUIDE financial calculator.

## Objectives
- Verify the accuracy of financial calculations.
- Test financial formulas using sample input values.
- Identify invalid numerical inputs.
- Check calculations involving negative, small, and large values.
- Evaluate how the calculator handles unusual and unexpected inputs.
- Improve confidence in the numerical outputs of the financial calculator.

## Testing Areas

1. **Formula Verification:** Tested Quick Ratio, Interest Coverage, Free Cash Flow, EPS, Dividend Yield, Growth, and CAGR.
2. **Input Validation:** Checked how the calculator handles missing, non-numeric, NaN, and infinite values.
3. **Boundary Testing:** Tested negative cash flow, small EPS values, large financial values, and declining growth.
4. **Numerical Accuracy:** Used `pytest.approx()` to verify calculated results with suitable precision.
5. **Robustness Testing:** Tested zero-value inputs, negative financial values, large numerical values, invalid CAGR periods, unsupported financial metrics, and invalid metric names.

## Tools and Technologies
- Python 3.13
- Pytest
- VS Code
- Financial Calculator Module

## Test Files
- `test_formula_verification.py`
- `test_robustness.py`

## Test Execution

Run the following command from the backend folder:

```powershell
python -m pytest .\validation_testing\ -v
```

## Test Results

| Testing Category | Total Tests | Passed | Failed |
|---|---:|---:|---:|
| Formula Verification and Validation | 16 | 16 | 0 |
| Robustness Testing | 11 | 11 | 0 |
| **Total** | **27** | **27** | **0** |

All 27 tests passed successfully.

## Conclusion
The testing confirms that the selected financial calculations produce the expected results for the tested inputs. Invalid inputs are checked to ensure they are rejected appropriately. Robustness testing further evaluates the calculator's behaviour with zero, negative, unusual, and large numerical values. This contribution supports the numerical accuracy and reliability of the FINGUIDE financial calculator.