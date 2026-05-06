import pandas as pd
import plotly.express as px
import streamlit as st

from crm_analysis import (
    prepare_crm_data,
    calculate_kpis,
    win_rate_by_segment,
    rep_performance,
    get_deal_risks,
    top_opportunities,
    generate_weekly_briefing,
)


# -----------------------------
# Streamlit Page Setup
# -----------------------------

st.set_page_config(
    page_title="AI Sales Ops Weekly Briefing Agent",
    page_icon="📊",
    layout="wide",
)

st.title("📊 AI Sales Ops Weekly Briefing Agent")

st.write(
    "Upload CRM data or use the sample dataset to generate a weekly Sales Ops briefing "
    "with pipeline insights, deal risks, rep performance, and recommended actions."
)


# -----------------------------
# Sidebar Controls
# -----------------------------

st.sidebar.header("Settings")

monthly_target = st.sidebar.number_input(
    "Monthly sales target",
    min_value=0,
    value=500000,
    step=50000,
)

uploaded_file = st.sidebar.file_uploader(
    "Upload CRM CSV",
    type=["csv"],
)

use_sample_data = st.sidebar.checkbox(
    "Use sample CRM data",
    value=True,
)


# -----------------------------
# Load Data
# -----------------------------

def load_data():
    """
    Loads uploaded CRM data or sample CRM data.
    """
    if uploaded_file is not None:
        return pd.read_csv(uploaded_file)

    if use_sample_data:
        return pd.read_csv("data/sample_crm_data.csv")

    return None


df_raw = load_data()

if df_raw is None:
    st.warning("Upload a CRM CSV or select sample CRM data to start.")
    st.stop()


# -----------------------------
# Prepare Data
# -----------------------------

try:
    df = prepare_crm_data(df_raw)
except Exception as error:
    st.error("There was an issue preparing the CRM data.")
    st.write(error)
    st.stop()


# -----------------------------
# Calculate Metrics
# -----------------------------

kpis = calculate_kpis(df, monthly_target=monthly_target)
briefing = generate_weekly_briefing(kpis)

segment_win_rate = win_rate_by_segment(df)
rep_summary = rep_performance(df)
no_follow_up_deals, stuck_deals = get_deal_risks(df)
top_deals = top_opportunities(df)

open_deals = df[df["status"] == "Open"]

pipeline_by_stage = (
    open_deals.groupby("stage", as_index=False)["deal_value"]
    .sum()
    .sort_values("deal_value", ascending=False)
)

pipeline_by_segment = (
    open_deals.groupby("segment", as_index=False)["deal_value"]
    .sum()
    .sort_values("deal_value", ascending=False)
)

forecast_by_rep = (
    open_deals.groupby("rep_name", as_index=False)["weighted_forecast"]
    .sum()
    .sort_values("weighted_forecast", ascending=False)
)

risk_summary = pd.DataFrame({
    "risk_type": ["No follow-up 14+ days", "Stuck in stage 21+ days"],
    "deal_count": [
        len(no_follow_up_deals),
        len(stuck_deals),
    ],
})

# -----------------------------
# KPI Cards
# -----------------------------

st.subheader("Weekly Sales Ops Snapshot")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Pipeline",
    f"€{kpis['total_pipeline_value']:,.0f}",
)

col2.metric(
    "New Pipeline This Week",
    f"€{kpis['new_pipeline_this_week']:,.0f}",
)

col3.metric(
    "Weighted Forecast",
    f"€{kpis['weighted_forecast_this_month']:,.0f}",
)

col4.metric(
    "Forecast Gap",
    f"€{kpis['forecast_gap']:,.0f}",
)

col5, col6, col7, col8 = st.columns(4)

col5.metric(
    "Deals Closing This Month",
    kpis["deals_closing_this_month_count"],
)

col6.metric(
    "Average Deal Size",
    f"€{kpis['average_deal_size']:,.0f}",
)

col7.metric(
    "Win Rate",
    f"{kpis['win_rate']:.1%}",
)

col8.metric(
    "Avg Sales Cycle",
    f"{kpis['average_sales_cycle']:.0f} days",
)

# -----------------------------
# Charts
# -----------------------------

st.subheader("Pipeline and Forecast Visuals")

chart_col_1, chart_col_2 = st.columns(2)

with chart_col_1:
    fig_pipeline_stage = px.bar(
        pipeline_by_stage,
        x="stage",
        y="deal_value",
        title="Open Pipeline by Stage",
        text_auto=True,
    )
    st.plotly_chart(fig_pipeline_stage, use_container_width=True)

with chart_col_2:
    fig_pipeline_segment = px.pie(
        pipeline_by_segment,
        names="segment",
        values="deal_value",
        title="Open Pipeline by Segment",
    )
    st.plotly_chart(fig_pipeline_segment, use_container_width=True)


chart_col_3, chart_col_4 = st.columns(2)

with chart_col_3:
    fig_forecast_rep = px.bar(
        forecast_by_rep,
        x="rep_name",
        y="weighted_forecast",
        title="Weighted Forecast by Rep",
        text_auto=True,
    )
    st.plotly_chart(fig_forecast_rep, use_container_width=True)

with chart_col_4:
    fig_risk_summary = px.bar(
        risk_summary,
        x="risk_type",
        y="deal_count",
        title="Deal Risk Summary",
        text_auto=True,
    )
    st.plotly_chart(fig_risk_summary, use_container_width=True)


if not segment_win_rate.empty:
    fig_win_rate_segment = px.bar(
        segment_win_rate,
        x="segment",
        y="win_rate",
        title="Win Rate by Segment",
        text_auto=".1%",
    )

    st.plotly_chart(fig_win_rate_segment, use_container_width=True)


# -----------------------------
# AI-Style Weekly Briefing
# -----------------------------

st.subheader("AI-Style Weekly Briefing")

with st.container(border=True):
    st.markdown("### Executive Summary")
    st.write(briefing["executive_summary"])

    st.markdown("### Key Risks")
    st.write(briefing["key_risks"])

    st.markdown("### Top Opportunities")
    st.write(briefing["top_opportunities"])

    st.markdown("### Recommended Actions")
    st.write(briefing["recommended_actions"])


# -----------------------------
# Tables
# -----------------------------

st.subheader("Deal Risk Tables")

risk_tab_1, risk_tab_2 = st.tabs(
    ["No Follow-Up 14+ Days", "Stuck in Stage 21+ Days"]
)

with risk_tab_1:
    st.dataframe(
        no_follow_up_deals[
            [
                "deal_name",
                "account_name",
                "rep_name",
                "segment",
                "stage",
                "deal_value",
                "days_since_last_activity",
                "close_date",
            ]
        ],
        use_container_width=True,
    )

with risk_tab_2:
    st.dataframe(
        stuck_deals[
            [
                "deal_name",
                "account_name",
                "rep_name",
                "segment",
                "stage",
                "deal_value",
                "days_in_current_stage",
                "close_date",
            ]
        ],
        use_container_width=True,
    )


st.subheader("Top Opportunities")

st.dataframe(
    top_deals[
        [
            "deal_name",
            "account_name",
            "rep_name",
            "segment",
            "stage",
            "deal_value",
            "weighted_forecast",
            "close_date",
        ]
    ],
    use_container_width=True,
)


st.subheader("Rep Performance")

st.dataframe(
    rep_summary,
    use_container_width=True,
)


st.subheader("Win Rate by Segment")

st.dataframe(
    segment_win_rate,
    use_container_width=True,
)


# -----------------------------
# Raw Data Preview
# -----------------------------

with st.expander("Preview CRM Data"):
    st.dataframe(df, use_container_width=True)