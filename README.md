# Visa DCF Valuation

**Samira Sewald**

This project examines Visa's intrinsic value using its FY2026 annual report. The DCF forecasts unlevered free cash flow through FY2031. I chose Visa because of its connection to my background in payments and financial analysis.

## Results

| Scenario | WACC | Terminal growth | Implied value per share |
|---|---:|---:|---:|
| Bear | 8.78% | 2.0% | $203.60 |
| Base | 8.78% | 2.5% | $280.27 |
| Bull | 8.78% | 3.0% | $354.98 |

The base case produces $531.2B in enterprise value and $523.3B in equity value. Approximately 76.8% of enterprise value comes from the discounted terminal value, illustrating the importance of the discount rate and long-term growth assumptions. These are illustrative model outputs, not a recommendation or company guidance.

![Projected cash flows](results/fcff_scenarios.png)

![Sensitivity grid](results/sensitivity.png)

## Methodology

- **Historical data:** FY2024–FY2026 income and cash-flow data, plus FY2025 and FY2026 balance-sheet data.
- **Operating model:** annual revenue and margin assumptions, a 20% modeled tax rate, depreciation and capital expenditures as shares of revenue, and a selected operating net working capital (NWC) ratio.
- **Unlevered cash flow:** FCFF = EBIT × (1 − tax rate) + D&A − capex − change in NWC.
- **Discount rate:** CAPM cost of equity = risk-free rate + beta × equity risk premium. WACC weights equity at the FY-end market price and uses debt carrying value as a market-debt proxy.
- **Terminal value:** Gordon growth method, discounted at year five.
- **Equity bridge:** enterprise value + unrestricted cash and investment securities − debt carrying value. Divide by period-end as-converted Class A equivalent shares.
- **Sensitivity:** a 5×5 two-variable grid and three operating scenarios. The Excel selector changes the active case, while Python returns all three at once.

## Run locally

Requires Python 3.10+; matplotlib is optional for charts.

```bash
python -m pip install -r requirements.txt
python dcf.py
python -m unittest discover -s tests -v
```

Open `Visa_DCF_Model.xlsx` in Excel; on the Valuation tab choose Bear, Base, or Bull. The yellow assumptions can be edited. The Checks tab validates key identities. Alternatively edit `data/assumptions.json` and rerun Python. The two implementations are independently calculated; the default base case agrees to the cent. If assumptions are changed manually, keep both sets synchronized. The notebook provides an interactive walkthrough of the Python model.

## File guide

- `Visa_DCF_Model.xlsx` — six-tab formula-driven workbook.
- `dcf.py` — reusable forecast and valuation functions, CSV exports, and visualization.
- `visa_dcf.ipynb` — notebook walkthrough.
- `data/actuals.csv` — source financial data (USD millions except price).
- `data/assumptions.json` — explicitly modeled inputs and scenarios.
- `results/` — reproducible cash flow forecasts, scenario valuation table, and sensitivity outputs.
- `tests/test_dcf.py` — eight automated checks covering calculations, model behavior, and safeguards.

## Source and limitations

[Visa Inc., FY2026 Form 10-K](https://www.sec.gov/Archives/edgar/data/1403161/000140316126000134/v-20260930.htm), filed November 5, 2026, fiscal year ended September 30, 2026. The consolidated statements provide revenue, operating income, D&A, capex and balance sheet figures. Note 5 provides closing stock prices, Note 10 debt carrying value, and Note 15 as-converted share counts.

FY2026 year-end is the model anchor, not a contemporaneous historical stock-picking exercise; the annual filing was published after the anchor date. CAPM, operating growth, margin and tax parameters are illustrative rather than sourced market forecasts. The selected NWC proxy includes receivables, current incentive assets and prepaids less payables, accrued compensation and current incentive liabilities; settlement balances, collateral, other accrued liabilities, taxes, litigation and noncurrent incentives are excluded. A negative NWC ratio leads to a cash benefit as the business grows. The model simplifies long-run reinvestment, treats investment securities as nonoperating assets, does not explicitly model acquisitions or separate litigation/regulatory outcomes, and uses a period-end as-converted share count (not a full incremental dilution estimate). These choices can materially affect the result. No future stock price is predicted.
