# Sales & Revenue Intelligence Forecasting Dashboard — Power BI Build Guide
Data: 20,000 orders, Jan 2023 – Dec 2025, 17 columns. Forecast: Jan–Dec 2026.

## 1. Load (≈5 min)
Power BI Desktop → Get Data → Text/CSV, load all 3 files: `fact_sales.csv`, `dim_date.csv`, `forecast_monthly.csv`.
Set types: order_date / date / month_start = Date; sales, profit, discount_amount, gross_sales, forecast, lower_80, upper_80, actual = Decimal.
`rating` has 200 blanks — leave as null (AVERAGE ignores them).

## 2. Model
- Mark `dim_date[date]` as Date table.
- `fact_sales[order_date]` → `dim_date[date]` (many-to-one, single).
- Create `dim_month` (Modeling → New table): `dim_month = SUMMARIZE(dim_date, dim_date[month_start], dim_date[year], dim_date[month_name], dim_date[month_num], dim_date[quarter])`.
  Relate `forecast_monthly[month_start]` → `dim_month[month_start]` (many-to-one). Use `dim_month[month_start]` as the axis on forecast visuals.
- Optional: `dim_category = DISTINCT(fact_sales[category])` etc. for cleaner slicers.
- Import `theme.json` (View → Themes → Browse).
- Paste `measures.dax` into a `_Measures` table (one by one: New measure).
- Create What-If parameter: Modeling → New parameter → "Growth Target %", 0–0.40, step 0.01, default 0.15.

## 3. Pages (16:9, 1280×720)
**Page 1 – Executive Overview**
- KPI cards: Revenue, Profit, Profit Margin %, Orders, AOV, Customers — each with YoY % (Revenue YoY %, Profit YoY %).
- Line: Revenue by `dim_date[year_month]` with Revenue LY as second line.
- Clustered bar: Revenue by category (Electronics dominates).
- Filled map / bar: Revenue by region and city (top 10).
- Slicers: Year, Quarter, Region, Channel (sync across pages).

**Page 2 – Revenue Forecast 2026** (main page)
- Line + shaded band chart on `dim_month[month_start]`: Actual Revenue, Forecast Revenue, Forecast Lower 80, Forecast Upper 80 (format lower/upper as light area/dashed lines; set X-axis to continuous).
- Cards: Forecast FY Revenue, Forecast Growth %, Target FY Revenue, Gap to Target, Target Status.
- What-If slider: Growth Target %.
- Table: month, Forecast, Lower, Upper.
- Small multiples (or slicer) on `forecast_monthly[member]` filtered to dimension = category / region to forecast each segment. Add visual filter metric = "sales".
- Text box: model name + backtest accuracy (see §5).

**Page 3 – Product & Category**: treemap (category→product), matrix of Revenue / Profit / Margin % / Avg Discount %, scatter (Avg Discount % vs Profit Margin %, size = Revenue), Loss Order % by category.

**Page 4 – Customers & Channels**: Revenue by channel and payment_method, age_group × gender, Returning Customer Rev %, Avg Rating by category, top 10 customers table.

**Page 5 – Seasonality & Insights**: heatmap matrix (month_name × year, Revenue), Festive Uplift % card, decomposition-style bar of Oct/Nov share per year. Add Key Influencers on Profit Margin % (explain by discount, channel, category).

Use Bookmarks + a navigation bar (Insert → Buttons → Navigator → Page navigator).

## 4. Key findings from the data (verify in your report)
- Revenue 2023 ₹66.2M → 2024 ₹69.4M (+4.9%) → 2025 ₹86.5M (+24.6%).
- Profit margin slipping: 15.9% → 15.4% → 15.2%.
- Electronics ≈ 84% of revenue (₹186.9M of ~₹222M); other four categories combined ≈ 16%. High concentration risk.
- Strong festive seasonality: Oct–Nov are the peak months every year (2025: Oct ₹9.8M, Nov ₹10.6M vs ~₹6M typical).
- 387 orders (1.9%) are loss-making; Electronics (121) and Clothing (102) lead.
- 2026 forecast: ≈ ₹88.9M (+2.7% vs 2025), peaking in Nov (~₹11.4M).

## 5. Forecast method & honest accuracy
Holt-Winters (damped additive trend, multiplicative 12-month seasonality), fitted per series on monthly totals; 80% bands from in-sample residuals. Series: Total + each category, region, channel, for both sales and profit.
Backtest (train 2023–24, predict 2025), file `model_backtest.csv`: Total MAPE 22.2%, versus 20.5% for a plain "same month last year" benchmark. So the model is **not clearly better than seasonal-naive at the total level**; by-region error is 28–33%. Cause: only 3 years of history and a few very large Electronics orders (max ₹302K vs ₹2.1K median) that make monthly totals noisy. Treat the monthly forecast as directional and lean on the 80% bands and the annual total (more stable than individual months).
Also note: the dataset ends 31 Dec 2025, but today is 26 Oct 2026 — the 2026 "forecast" can now be compared to real 2026 actuals if you have them. Appending Jan–Sep 2026 data and refitting would materially improve it.

## 6. Refreshing the forecast
Rerun `build.py` on updated data (`python3 build.py sales_data.csv outdir`) and refresh the 3 CSVs in Power BI. Or in Power BI Desktop, you can also use the built-in Analytics-pane Forecast on a line chart as a quick cross-check (needs ≥ 3 seasons — you have exactly 3).
