"""Streamlit dashboard entrypoint for TIE."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import Config


st.set_page_config(page_title=Config.DASHBOARD_TITLE, layout=Config.DASHBOARD_LAYOUT)
st.title("TIE - Trivin Insight Engine")
st.caption("Employee engagement survey analysis platform")


def _find_latest_sample_file() -> Path | None:
    """Return most recent sample or raw survey CSV file if available."""
    sample_candidates = sorted(Config.SAMPLE_DATA_PATH.glob("survey_data_sample_*.csv"), reverse=True)
    if sample_candidates:
        return sample_candidates[0]

    raw_file = Config.get_data_file_path("survey_data.csv", "raw")
    if raw_file.exists():
        return raw_file

    return None


@st.cache_data
def _load_data(csv_path: Path) -> pd.DataFrame:
    """Load dataset for dashboard rendering."""
    df = pd.read_csv(csv_path)
    if "survey_date" in df.columns:
        df["survey_date"] = pd.to_datetime(df["survey_date"], errors="coerce")
    return df


source_file = _find_latest_sample_file()

if source_file is None:
    st.warning("No survey data found. Run data/sample/generate_sample_data.py first.")
    st.stop()

st.success(f"Loaded: {source_file.name}")
df = _load_data(source_file)

if df.empty:
    st.error("The loaded dataset is empty.")
    st.stop()

required = set(Config.REQUIRED_COLUMNS)
missing = required - set(df.columns)
if missing:
    st.error(f"Missing required columns: {', '.join(sorted(missing))}")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Responses", f"{len(df):,}")
col2.metric("Departments", df["department"].nunique())
col3.metric(
    "Avg Satisfaction",
    f"{df['satisfaction_score'].mean():.2f}",
)

st.subheader("Satisfaction Score Distribution")
hist = px.histogram(
    df,
    x="satisfaction_score",
    nbins=5,
    color_discrete_sequence=[Config.COLOR_PALETTE[0]],
)
st.plotly_chart(hist, use_container_width=True)

st.subheader("Dissatisfaction Rate by Department")
dissatisfied = (df["satisfaction_score"] <= Config.SATISFACTION_THRESHOLD).astype(int)
department_summary = (
    df.assign(is_dissatisfied=dissatisfied)
    .groupby("department", as_index=False)["is_dissatisfied"]
    .mean()
    .sort_values("is_dissatisfied", ascending=False)
)
department_summary["is_dissatisfied"] = department_summary["is_dissatisfied"] * 100

bar = px.bar(
    department_summary,
    x="department",
    y="is_dissatisfied",
    labels={"is_dissatisfied": "Dissatisfaction Rate (%)", "department": "Department"},
    color_discrete_sequence=[Config.DISSATISFACTION_COLOR],
)
bar.update_layout(xaxis_tickangle=-25)
st.plotly_chart(bar, use_container_width=True)

if "survey_date" in df.columns and df["survey_date"].notna().any():
    st.subheader("Monthly Sentiment Trend")
    timeline = (
        df.dropna(subset=["survey_date"])
        .assign(month=lambda x: x["survey_date"].dt.to_period("M").dt.to_timestamp())
        .groupby("month", as_index=False)["satisfaction_score"]
        .mean()
    )
    line = px.line(
        timeline,
        x="month",
        y="satisfaction_score",
        markers=True,
        labels={"month": "Month", "satisfaction_score": "Average Satisfaction"},
        color_discrete_sequence=[Config.SATISFACTION_COLOR],
    )
    st.plotly_chart(line, use_container_width=True)

st.subheader("Preview")
st.dataframe(df.head(20), use_container_width=True)
