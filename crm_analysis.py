import pandas as pd
from datetime import datetime


# -----------------------------
# CRM Analysis Logic
# -----------------------------
# This file contains the business logic for the Sales Ops briefing agent.
# It calculates KPIs, detects risks, creates forecast logic, and generates briefing text.


STAGE_PROBABILITIES = {
    "Discovery": 0.10,
    "Demo": 0.25,
    "Proposal": 0.50,
    "Negotiation": 0.75,
    "Closed Won": 1.00,
    "Closed Lost": 0.00,
}

## Cleans the CSV and creates helper columns like days since last activity and weighted forecast.
def prepare_crm_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans and prepares CRM data for analysis.
    Converts date columns, fills missing values, and creates useful helper columns.
    """
    df = df.copy()

    date_columns = [
        "created_date",
        "close_date",
        "last_activity_date",
        "stage_entered_date",
        "won_date",
        "lost_date",
    ]

    for column in date_columns:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    df["deal_value"] = pd.to_numeric(df["deal_value"], errors="coerce").fillna(0)

    today = pd.Timestamp(datetime.today().date())

    df["days_since_last_activity"] = (today - df["last_activity_date"]).dt.days
    df["days_in_current_stage"] = (today - df["stage_entered_date"]).dt.days

    df["stage_probability"] = df["stage"].map(STAGE_PROBABILITIES).fillna(0)
    df["weighted_forecast"] = df["deal_value"] * df["stage_probability"]

    return df

## Calculates the main Sales Ops KPIs.
def calculate_kpis(df: pd.DataFrame, monthly_target: float) -> dict:
    """
    Calculates core Sales Ops KPIs.
    """
    today = pd.Timestamp(datetime.today().date())
    start_of_week = today - pd.Timedelta(days=today.weekday())
    start_of_month = today.replace(day=1)
    end_of_month = start_of_month + pd.offsets.MonthEnd(0)

    open_deals = df[df["status"] == "Open"]
    closed_deals = df[df["status"].isin(["Won", "Lost"])]
    won_deals = df[df["status"] == "Won"]

    total_pipeline_value = open_deals["deal_value"].sum()

    new_pipeline_this_week = open_deals[
        open_deals["created_date"] >= start_of_week
    ]["deal_value"].sum()

    deals_closing_this_month = open_deals[
        (open_deals["close_date"] >= start_of_month)
        & (open_deals["close_date"] <= end_of_month)
    ]

    average_deal_size = df["deal_value"].mean()

    if len(closed_deals) > 0:
        win_rate = len(won_deals) / len(closed_deals)
    else:
        win_rate = 0

    closed_with_dates = closed_deals.copy()
    closed_with_dates["closed_date"] = closed_with_dates["won_date"].fillna(
        closed_with_dates["lost_date"]
    )
    closed_with_dates["sales_cycle_days"] = (
        closed_with_dates["closed_date"] - closed_with_dates["created_date"]
    ).dt.days

    average_sales_cycle = closed_with_dates["sales_cycle_days"].mean()

    no_follow_up_deals = open_deals[open_deals["days_since_last_activity"] >= 14]

    stuck_deals = open_deals[open_deals["days_in_current_stage"] >= 21]

    weighted_forecast_this_month = deals_closing_this_month["weighted_forecast"].sum()
    forecast_gap = monthly_target - weighted_forecast_this_month

    return {
        "total_pipeline_value": total_pipeline_value,
        "new_pipeline_this_week": new_pipeline_this_week,
        "deals_closing_this_month_count": len(deals_closing_this_month),
        "deals_closing_this_month_value": deals_closing_this_month["deal_value"].sum(),
        "average_deal_size": average_deal_size,
        "win_rate": win_rate,
        "average_sales_cycle": average_sales_cycle,
        "no_follow_up_count": len(no_follow_up_deals),
        "stuck_deals_count": len(stuck_deals),
        "weighted_forecast_this_month": weighted_forecast_this_month,
        "forecast_gap": forecast_gap,
    }

## Shows which customer segments convert better.
def win_rate_by_segment(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates win rate by customer segment.
    """
    closed_deals = df[df["status"].isin(["Won", "Lost"])]

    if closed_deals.empty:
        return pd.DataFrame(columns=["segment", "closed_deals", "won_deals", "win_rate"])

    segment_summary = (
        closed_deals.groupby("segment")
        .agg(
            closed_deals=("deal_id", "count"),
            won_deals=("status", lambda x: (x == "Won").sum()),
        )
        .reset_index()
    )

    segment_summary["win_rate"] = (
        segment_summary["won_deals"] / segment_summary["closed_deals"]
    )

    return segment_summary

## Summarizes pipeline and won revenue by rep.
def rep_performance(df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarizes performance by sales rep.
    """
    rep_summary = (
        df.groupby("rep_name")
        .agg(
            total_deals=("deal_id", "count"),
            open_pipeline=("deal_value", lambda x: x[df.loc[x.index, "status"] == "Open"].sum()),
            won_revenue=("deal_value", lambda x: x[df.loc[x.index, "status"] == "Won"].sum()),
            avg_deal_size=("deal_value", "mean"),
        )
        .reset_index()
    )

    return rep_summary.sort_values("won_revenue", ascending=False)

## Finds risky deals with no follow-up or stuck stages.
def get_deal_risks(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Returns risky deals:
    1. Deals with no follow-up in 14+ days
    2. Deals stuck in the same stage for 21+ days
    """
    open_deals = df[df["status"] == "Open"]

    no_follow_up_deals = open_deals[
        open_deals["days_since_last_activity"] >= 14
    ].sort_values("days_since_last_activity", ascending=False)

    stuck_deals = open_deals[
        open_deals["days_in_current_stage"] >= 21
    ].sort_values("days_in_current_stage", ascending=False)

    return no_follow_up_deals, stuck_deals

## Finds the highest-value open deals based on forecast probability.
def top_opportunities(df: pd.DataFrame, limit: int = 5) -> pd.DataFrame:
    """
    Returns top open opportunities based on weighted forecast.
    """
    open_deals = df[df["status"] == "Open"]

    return open_deals.sort_values(
        "weighted_forecast", ascending=False
    ).head(limit)

## Creates the weekly report text.
def generate_weekly_briefing(kpis: dict) -> dict:
    """
    Generates an AI-style weekly Sales Ops briefing using simple business rules.
    This version is intentionally rule-based so the project works without API keys.
    """

    pipeline = kpis["total_pipeline_value"]
    new_pipeline = kpis["new_pipeline_this_week"]
    forecast = kpis["weighted_forecast_this_month"]
    forecast_gap = kpis["forecast_gap"]
    closing_deals_count = kpis["deals_closing_this_month_count"]
    closing_deals_value = kpis["deals_closing_this_month_value"]
    no_follow_up_count = kpis["no_follow_up_count"]
    stuck_deals_count = kpis["stuck_deals_count"]
    win_rate = kpis["win_rate"]
    avg_sales_cycle = kpis["average_sales_cycle"]

    # Forecast diagnosis
    if forecast_gap > 0:
        forecast_status = "below target"
        forecast_sentence = (
            f"The team is currently €{forecast_gap:,.0f} below the monthly target "
            f"based on weighted forecast."
        )
    else:
        forecast_status = "above target"
        forecast_sentence = (
            f"The team is currently €{abs(forecast_gap):,.0f} above the monthly target "
            f"based on weighted forecast."
        )

    # Pipeline creation diagnosis
    if new_pipeline < pipeline * 0.05:
        pipeline_creation_signal = (
            "New pipeline creation looks weak relative to total open pipeline."
        )
    elif new_pipeline < pipeline * 0.15:
        pipeline_creation_signal = (
            "New pipeline creation is moderate and should be monitored."
        )
    else:
        pipeline_creation_signal = (
            "New pipeline creation looks healthy this week."
        )

    # Risk diagnosis
    if no_follow_up_count + stuck_deals_count == 0:
        risk_signal = (
            "No major deal hygiene risks were detected this week."
        )
    elif no_follow_up_count + stuck_deals_count <= 5:
        risk_signal = (
            "There are some manageable deal hygiene risks that should be reviewed."
        )
    else:
        risk_signal = (
            "Deal hygiene risk is elevated and requires manager attention."
        )

    # Win rate diagnosis
    if win_rate >= 0.35:
        win_rate_signal = "Win rate is strong for the current closed-deal sample."
    elif win_rate >= 0.20:
        win_rate_signal = "Win rate is acceptable but leaves room for improvement."
    else:
        win_rate_signal = "Win rate is low and should be investigated by segment and rep."

    executive_summary = (
        f"Open pipeline stands at €{pipeline:,.0f}, with €{new_pipeline:,.0f} "
        f"in new pipeline created this week. The weighted forecast for deals closing "
        f"this month is €{forecast:,.0f}. The team is currently {forecast_status}. "
        f"{forecast_sentence} {pipeline_creation_signal}"
    )

    key_risks = (
        f"{risk_signal} There are {no_follow_up_count} open deals with no follow-up "
        f"in 14+ days and {stuck_deals_count} open deals stuck in the same stage "
        f"for 21+ days. These risks may reduce forecast accuracy if not reviewed."
    )

    top_opportunities = (
        f"There are {closing_deals_count} open deals expected to close this month, "
        f"representing €{closing_deals_value:,.0f} in pipeline. The team should focus "
        f"on late-stage opportunities with high weighted forecast value, especially "
        f"Proposal and Negotiation deals."
    )

    recommended_actions = (
        f"Recommended actions: first, review all dormant deals with no recent activity. "
        f"Second, inspect stuck deals by stage to identify blockers. Third, prioritize "
        f"high-value opportunities closing this month to reduce the forecast gap. "
        f"Fourth, review conversion performance because {win_rate_signal.lower()} "
        f"Average sales cycle is currently {avg_sales_cycle:.0f} days, so slow-moving "
        f"deals should be challenged before the next forecast meeting."
    )

    return {
        "executive_summary": executive_summary,
        "key_risks": key_risks,
        "top_opportunities": top_opportunities,
        "recommended_actions": recommended_actions,
    }