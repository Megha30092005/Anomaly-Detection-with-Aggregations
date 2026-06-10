from pathlib import Path
import subprocess
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

from src.detector import detect_anomalies, load_raw_metrics, load_all_scores
from src.groq_explainer import explain_anomalies_with_groq


st.set_page_config(
    page_title="Anomaly Detection with Aggregations",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Anomaly Detection with Aggregations")
st.caption("SQL-based anomaly detection with Groq AI business explanations — no ML model required.")


def project_file_exists(path: str) -> bool:
    return Path(path).exists()


with st.sidebar:
    st.header("Detection Settings")

    z_threshold = st.slider(
        "Z-score threshold",
        min_value=1.0,
        max_value=4.0,
        value=2.5,
        step=0.1,
        help="Higher threshold means fewer anomalies. 2σ can create many false positives.",
    )

    min_pct_change = st.slider(
        "Minimum % change",
        min_value=0,
        max_value=100,
        value=25,
        step=5,
        help="Avoid alerts that are statistically unusual but too small for business action.",
    )

    max_alerts_per_day = st.slider(
        "Max alerts per day",
        min_value=1,
        max_value=25,
        value=10,
        step=1,
        help="Controls alert fatigue by showing only top severity anomalies per day.",
    )

    st.divider()
    st.subheader("Setup Helper")

    if st.button("Generate sample data and database"):
        subprocess.run([sys.executable, "src/generate_data.py"], check=True)
        subprocess.run([sys.executable, "src/database.py"], check=True)
        st.success("Sample data and database created. Refresh the app if needed.")


db_ready = project_file_exists("output/business_metrics.db")

if not db_ready:
    st.warning("Database not found. Click **Generate sample data and database** in the sidebar.")
    st.stop()


raw_df = load_raw_metrics()
scores_df = load_all_scores()
anomalies_df = detect_anomalies(
    z_threshold=z_threshold,
    min_pct_change=float(min_pct_change),
    max_alerts_per_day=max_alerts_per_day,
)

metric_count = raw_df["metric_name"].nunique()
total_days = raw_df["event_date"].nunique()
total_anomalies = len(anomalies_df)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Metrics Tracked", metric_count)
col2.metric("Days Analyzed", total_days)
col3.metric("Anomalies Flagged", total_anomalies)
col4.metric("Alert Cap / Day", max_alerts_per_day)

st.divider()

left, right = st.columns([2, 1])

with left:
    st.subheader("Metric Trend")
    selected_metric = st.selectbox(
        "Choose metric",
        sorted(raw_df["metric_name"].unique()),
    )

    metric_df = raw_df[raw_df["metric_name"] == selected_metric].copy()
    metric_anomalies = anomalies_df[anomalies_df["metric_name"] == selected_metric].copy()

    fig = px.line(
        metric_df,
        x="event_date",
        y="metric_value",
        title=f"{selected_metric.title()} Trend",
        markers=True,
    )

    if not metric_anomalies.empty:
        fig.add_scatter(
            x=metric_anomalies["event_date"],
            y=metric_anomalies["metric_value"],
            mode="markers",
            name="Anomaly",
            marker=dict(size=12, symbol="x"),
        )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Pressure Test")
    st.write(
        """
        **2σ threshold** may catch many normal values.

        **Seasonality matters:** compare December with seasonal history, not only yesterday.

        **Alert fatigue:** if 1000 anomalies appear, only top business-impact alerts should be shown.
        """
    )

st.divider()

st.subheader("Detected Anomalies")

if anomalies_df.empty:
    st.info("No anomalies found for the selected thresholds.")
else:
    st.dataframe(
        anomalies_df[
            [
                "event_date",
                "metric_name",
                "direction",
                "metric_value",
                "expected_value",
                "std_dev",
                "z_score",
                "pct_change",
                "business_weight",
                "severity_score",
            ]
        ],
        use_container_width=True,
    )

st.divider()

st.subheader("Groq AI Business Explanation")

if st.button("Generate AI Explanation"):
    with st.spinner("Generating business explanation..."):
        explanation = explain_anomalies_with_groq(anomalies_df)
    st.markdown(explanation)

with st.expander("View all SQL scores"):
    st.dataframe(scores_df, use_container_width=True)
