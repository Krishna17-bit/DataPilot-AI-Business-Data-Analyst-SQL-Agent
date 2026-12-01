from pathlib import Path

from src.analytics import forecast_series
from src.data_engine import execute_sql, profile_table, read_path
from src.report_builder import generate_report_markdown


def main():
    bundle = read_path(Path(__file__).with_name("synthetic_sales.csv"))
    sales = bundle.tables["synthetic_sales"]
    profile = profile_table(sales)
    query = "SELECT region, SUM(revenue) AS revenue FROM synthetic_sales GROUP BY region ORDER BY region"
    totals, message = execute_sql(bundle.tables, query)
    if totals is None:
        raise RuntimeError(message)
    forecast = forecast_series(sales, periods=30, date_col="date", metric_col="revenue")
    if forecast.empty:
        raise RuntimeError("Expected a forecast from the synthetic data")
    report = generate_report_markdown(
        "operations", "Synthetic sales", sales, profile, {"Total revenue": int(totals["revenue"].sum())},
        forecast=forecast, sql_used=query,
    )
    print("Profiled rows:", profile["rows"])
    print(totals.to_string(index=False))
    print(report)


if __name__ == "__main__":
    main()
