# Sales & Revenue Intelligence Forecasting Dashboard | Power BI

A 3-page interactive Power BI dashboard built on **20,000 orders (₹222M revenue, 2023-2025)**. It tracks sales KPIs, forecasts 2026 revenue against a growth target, and uncovers seasonality, product and profitability insights.

## Data source

The data is the **India Retail Sales Dataset 2023-2025** on Kaggle by Abiram Bharathi S.A: a *synthetic but realistic* dataset of 20,000 retail orders across 17 Indian cities, 4 regions and 3 channels (January 2023 to December 2025). It is licensed **CC0 (Public Domain)**. This is a practice dataset, so the findings below show the analysis method and not the results of a real business.

## Dashboard preview

### 1. Overview
KPI cards (Revenue, Profit, Profit Margin %, Orders, AOV, Avg Rating), this year vs last year trend, and revenue by channel, category and region. Slicers: Year, Region, Category, Channel. *(Screenshot shows Year = 2025.)*

![Overview](images/01-overview.jpg)

### 2. Forecast 2026
2026 monthly revenue forecast with an 80% range, a growth-target slider, gap to target and status.

![Forecast](images/02-forecast.jpg)

### 3. Insights
Seasonality heatmap, discount vs profit margin by product, top 10 cities, category treemap and key findings. *(Screenshot shows Year = All.)*

![Insights](images/03-insights.jpg)

## Key findings (on this dataset)

- **Electronics drives 84% of revenue** (₹187M of ₹222M), a concentration risk.
- **Oct-Nov generate about 25% of yearly revenue**, 71.6% above an average month.
- **Profit margin is slowly falling:** 15.9% (2023), 15.4% (2024), 15.2% (2025).
- **1.9% of orders (387) lose money.** Electronics and Clothing are worst at 2.2%.
- **South is the top region** (₹70M); East is the lowest (₹37M).
- **2026 forecast: ₹89M (+2.8% vs 2025)**, below a 31% growth target (gap of ₹24.4M).

## Recommendations

1. Plan inventory and marketing around the Oct-Nov peak.
2. Audit loss-making orders (especially Electronics and Clothing) and review discounting.
3. Diversify beyond Electronics and grow the East region.

## What is in this project

| Area | Details |
|---|---|
| Data prep | Cleaned and typed the data in Power Query |
| Data model | Star schema: sales fact table, date table (marked as date table), forecast table |
| DAX | 30+ measures: KPIs (Revenue, Profit, Margin %, AOV, Loss Order %), time intelligence (YoY, YTD, MoM, rolling 3-month), forecast, target gap, ranking and share |
| Report design | 3 pages, synced slicers, page navigation, custom theme |
| Forecast | Holt-Winters time-series model in Python, loaded into Power BI |

## Forecast method

The 2026 forecast is created by `build.py`:

1. Sales are summed by month, for the total and for each category, region and channel.
2. A **Holt-Winters model (damped trend, multiplicative seasonality)** is fitted to each monthly series. It learns the current level, the trend and the 12-month seasonal pattern (the Oct-Nov peak).
3. The model forecasts 12 months ahead (2026).
4. An **approximate 80% range** is built from the model's past errors. It widens with the forecast horizon.
5. The result is saved as `forecast_monthly.csv` and loaded into Power BI. Power BI only displays the forecast; the **Growth Target %** slider is the only live calculation (Target = last actual year × (1 + slider)).

### Accuracy (backtest)

The model was trained on 2023-2024 and tested on 2025.

| View | Holt-Winters error (MAPE) | "Repeat last year" error |
|---|---|---|
| Total sales | 22.2% | 20.5% |

The model does **not** clearly beat simply repeating last year's monthly numbers for total sales, so the forecast is a rough guide. Use the **annual total and the range**, not individual months. This limit is stated on the Forecast page.

## Note on how this was built

The Power BI report (data model, DAX measures, visuals, insights and recommendations) is my work. The Python forecasting script (`build.py`) was developed with AI assistance. I have run it, reproduced the dashboard numbers (2026 forecast of ₹88.9M) and I am studying how it works.

## Repository structure

```
.
├── README.md
├── images/                  Dashboard screenshots
├── build.py                 Forecast and data-prep script (Python)
├── measures.dax             All DAX measures
├── theme.json               Power BI theme
├── POWERBI_BUILD_GUIDE.md   Step-by-step build guide
├── data/
│   ├── fact_sales.csv       Sales fact table (20,000 orders)
│   ├── dim_date.csv         Date table
│   ├── forecast_monthly.csv Actuals + 2026 forecast with 80% range
│   └── model_backtest.csv   2025 backtest results
└── dashboard.pbix           Power BI report (add this file)
```

## How to run

**Rebuild the forecast data** (needs Python with `pandas`, `numpy`, `scipy`):

```bash
pip install pandas numpy scipy
python build.py data/fact_sales.csv data
```

This regenerates `forecast_monthly.csv`, `model_backtest.csv`, `dim_date.csv` and `fact_sales.csv`, and prints the backtest and forecast.

**Open the report:** open `dashboard.pbix` in Power BI Desktop. To rebuild from scratch, follow `POWERBI_BUILD_GUIDE.md`, import `theme.json` and paste the measures from `measures.dax` into a `_Measures` table.

## Tools

Power BI · DAX · Power Query · Python (pandas, numpy, scipy) · Data Modelling · Data Visualization · Time-Series Forecasting
