"""Backtest a seasonal-naive revenue baseline on simulated monthly data."""

import random

from dashboard_utils import bar_panel, make_record, save_dashboard, save_project_data


def main() -> None:
    rng = random.Random(1010)
    months = [f"{2023 + i // 12}-{i % 12 + 1:02d}" for i in range(48)]
    seasonality = [0.88, 0.90, 0.96, 0.98, 1.02, 1.05, 0.97, 1.00, 1.04, 1.08, 1.15, 1.28]
    actual = [round((18000 + i * 440) * seasonality[i % 12] * rng.uniform(0.94, 1.06), 2)
              for i in range(48)]
    train, holdout = actual[:36], actual[36:]
    forecasts = [round(train[-12 + i] * 1.14, 2) for i in range(12)]
    errors = [prediction - observed for prediction, observed in zip(forecasts, holdout)]
    mape = sum(abs(error / observed) for error, observed in zip(errors, holdout)) / len(holdout)
    save_project_data(
        "markets_risk_forecasts.csv", "day_10_revenue_forecast", "forecast_backtest",
        [make_record(months[i + 36], date=months[i + 36], category="monthly_revenue",
                     segment="holdout", metrics=[("actual_revenue_usd", holdout[i]),
                                                  ("forecast_revenue_usd", forecasts[i]),
                                                  ("forecast_error_usd", errors[i])])
         for i in range(12)],
    )
    save_dashboard(
        filename="day_10_forecast_dashboard.svg",
        title="Revenue forecast backtest",
        subtitle="Seasonal-naive baseline with a reserved 12-month holdout  |  synthetic revenue, not financial advice",
        kpis=[
            ("TRAINING MONTHS", "36", "2023–2025"),
            ("HOLDOUT MONTHS", "12", "reserved from fitting"),
            ("HOLDOUT MAPE", f"{mape:.1%}", "mean absolute percentage error"),
            ("NEXT-YEAR ESTIMATE", f"${sum(forecasts):,.0f}", "illustrative baseline"),
        ],
        panels=[
            {
                "type": "line",
                "title": "Holdout actual versus forecast",
                "series": [
                    {"name": "Actual", "labels": months[-12:], "values": holdout},
                    {"name": "Forecast", "labels": months[-12:], "values": forecasts},
                ],
            },
            bar_panel("Monthly forecast error", [f"M{i:02d}" for i in range(1, 13)], errors),
            bar_panel("Average revenue by calendar month",
                      ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
                      [sum(actual[m::12]) / len(actual[m::12]) for m in range(12)]),
            bar_panel("Annual revenue", ["2023", "2024", "2025", "2026 forecast"],
                      [sum(actual[0:12]), sum(actual[12:24]), sum(actual[24:36]), sum(forecasts)]),
        ],
    )
    print(f"Forecast backtest complete: holdout MAPE {mape:.1%}; 12-month estimate ${sum(forecasts):,.0f}.")


if __name__ == "__main__":
    main()
