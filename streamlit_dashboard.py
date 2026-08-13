import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="SCADA Alarm Dashboard", layout="wide")

SHEET_URL = "https://docs.google.com/spreadsheets/d/12xq8SXv-Ro7XciRWY2KPZs3RvTKBytJZN9LUiH9Eo84/export?format=csv"

# Auto refresh every 5 seconds
st.query_params["refresh"] = datetime.now().timestamp()

@st.cache_data(ttl=5)
def load_data():
    df = pd.read_csv(SHEET_URL)

    # Auto detect timestamp column
    for col in df.columns:
        if "time" in col.lower():
            time_col = col
            break

    df[time_col] = pd.to_datetime(df[time_col], errors="coerce")

    return df, time_col

df, time_col = load_data()

st.title("SCADA Alarm Management Dashboard")
st.caption("Live real-time alarm data from Google Sheets")

c1, c2, c3 = st.columns(3)
c1.metric("Total Alarms", len(df))
c2.metric("Active Alarms", len(df[df["State"] == "ACTIVE"]))
c3.metric("Critical Alarms", len(df[df["Priority"] == "CRITICAL"]))

st.divider()

st.subheader("Live Alarm Table")
st.dataframe(df.tail(15), width="stretch")

st.divider()

c4, c5 = st.columns(2)
with c4:
    st.subheader("Alarm State Distribution")
    st.bar_chart(df["State"].value_counts())

with c5:
    st.subheader("Alarm Priority Distribution")
    st.bar_chart(df["Priority"].value_counts())

st.divider()

st.subheader("Alarm Trend Over Time")
trend = df.groupby(df[time_col].dt.minute).size()
st.line_chart(trend)
