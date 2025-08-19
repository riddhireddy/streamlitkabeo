import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="Optimization Dashboard", layout="wide")

# --- Left-aligned Back Button Above Title ---
col_back, _ = st.columns([1, 9])
with col_back:
    if st.button("⬅ Back", use_container_width=True):
        st.switch_page("pages/home.py")

# --- Page Title and Subtitle ---
st.markdown("""
    <h1 style='text-align: center;'>📊 Optimization Comparison Dashboard</h1>
    <div style='text-align: center; font-size: 16px; color: #aaa;'>
        Visualize and compare energy optimization results across building types.<br>
        Use filters to explore energy reduction patterns and export the data if needed.
    </div>
    <hr>
""", unsafe_allow_html=True)


# --- Load Data ---
def load_optimization_data():
    db_map = {
        'Residential': 'residential_optimization.db',
        'Commercial': 'commercial_optimization.db',
        'Industrial': 'industrial_optimization.db'
    }

    all_data = []
    for btype, db_path in db_map.items():
        try:
            conn = sqlite3.connect(db_path)
            df = pd.read_sql_query("SELECT * FROM optimizations", conn)
            df["Building Type"] = btype
            df["input_mode"] = df["input_mode"].astype(str).str.lower().replace({
                "manual input": "Manual",
                "manual upload": "Manual",
                "manual": "Manual"
            })
            all_data.append(df)
            conn.close()
        except Exception as e:
            st.warning(f"Could not load data for {btype}: {e}")

    if all_data:
        return pd.concat(all_data, ignore_index=True)
    return pd.DataFrame()

# --- Load All Optimization Results ---
df = load_optimization_data()

if df.empty:
    st.error("No optimization data available across any building types.")
    st.stop()

# --- Filters ---
st.sidebar.header("🔍 Filters")
building_filter = st.sidebar.multiselect("Building Type", options=df["Building Type"].unique(), default=df["Building Type"].unique())
mode_filter = st.sidebar.multiselect("Input Mode", options=df["input_mode"].unique(), default=["Manual"])
date_filter_start = st.sidebar.date_input("Start Date", value=pd.to_datetime(df["timestamp"]).min().date())
date_filter_end = st.sidebar.date_input("End Date", value=pd.to_datetime(df["timestamp"]).max().date())

# --- Apply Filters ---
df_filtered = df[
    (df["Building Type"].isin(building_filter)) &
    (df["input_mode"].isin(mode_filter)) &
    (pd.to_datetime(df["timestamp"]).dt.date >= date_filter_start) &
    (pd.to_datetime(df["timestamp"]).dt.date <= date_filter_end)
]

if df_filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# --- Clean Data ---
for col in ["Original Energy (kWh)", "Target Energy (kWh)", "Optimized Energy (kWh)"]:
    df_filtered[col] = pd.to_numeric(df_filtered[col], errors="coerce")

df_filtered["timestamp"] = pd.to_datetime(df_filtered["timestamp"])
df_filtered["Reduction (%)"] = 100 * (1 - df_filtered["Optimized Energy (kWh)"] / df_filtered["Original Energy (kWh)"])

# --- Metrics Summary Table ---
st.markdown("### 📋 Optimization Summary Table")
display_cols = [
    "timestamp", "Building Type", "input_mode", "Original Energy (kWh)",
    "Target Energy (kWh)", "Optimized Energy (kWh)",
    "Lighting Points (Optimized)", "HVAC Load Points (Optimized)",
    "Indoor Temperature (°C) (Optimized)", "Number of Plugs (Optimized)"
]

try:
    st.dataframe(df_filtered[display_cols].sort_values("timestamp", ascending=False), use_container_width=True)
except Exception as e:
    st.error(f"⚠️ Could not render the summary table due to decoding issue: {e}")

# --- Download ---
st.download_button(
    label="📥 Download Filtered Results as CSV",
    data=df_filtered.to_csv(index=False),
    file_name="optimization_comparison_filtered.csv",
    mime="text/csv"
)

# --- Energy Comparison Bar Chart ---
st.markdown("### 📈 Average Energy Values by Building Type")
bar_df = df_filtered.groupby("Building Type").agg({
    "Original Energy (kWh)": "mean",
    "Optimized Energy (kWh)": "mean",
    "Target Energy (kWh)": "mean"
}).reset_index()

bar_fig = go.Figure()
bar_fig.add_trace(go.Bar(
    x=bar_df["Building Type"],
    y=bar_df["Original Energy (kWh)"],
    name="Original",
    marker_color="indianred"
))
bar_fig.add_trace(go.Bar(
    x=bar_df["Building Type"],
    y=bar_df["Target Energy (kWh)"],
    name="Target",
    marker_color="gold"
))
bar_fig.add_trace(go.Bar(
    x=bar_df["Building Type"],
    y=bar_df["Optimized Energy (kWh)"],
    name="Optimized",
    marker_color="seagreen"
))
bar_fig.update_layout(
    barmode='group',
    title="Average Energy Comparison by Building Type",
    xaxis_title="Building Type",
    yaxis_title="Energy (kWh)",
    title_x=0.5
)
st.plotly_chart(bar_fig, use_container_width=True)

# --- Trend Over Time Plot ---
st.markdown("### 📊 Optimized Energy Trend Over Time")
trend_df = df_filtered.copy()
trend_df["Date"] = trend_df["timestamp"].dt.date
trend_grouped = trend_df.groupby(["Date", "Building Type"]).agg({
    "Original Energy (kWh)": "mean",
    "Target Energy (kWh)": "mean",
    "Optimized Energy (kWh)": "mean"
}).reset_index()

if not trend_grouped.empty:
    fig2 = px.line(
        trend_grouped,
        x="Date",
        y="Optimized Energy (kWh)",
        color="Building Type",
        title="Daily Optimized Energy Consumption Trend",
        markers=True,
        color_discrete_sequence=px.colors.qualitative.Set1
    )
    fig2.update_layout(title_x=0.5, xaxis_title="Date", yaxis_title="Energy (kWh)")
    st.plotly_chart(fig2, use_container_width=True)


st.markdown("### 📦 Distribution of Energy Reduction (%) by Building Type")
fig_box = px.box(
    df_filtered,
    x="Building Type",
    y="Reduction (%)",
    points="outliers",
    color="Building Type",
    title="Distribution of Optimization Effectiveness by Building Type",
    color_discrete_sequence=px.colors.qualitative.Pastel
)
fig_box.update_layout(title_x=0.5, yaxis_title="Reduction (%)")
st.plotly_chart(fig_box, use_container_width=True)

st.markdown("### 🕸️ Optimized Control Parameters by Building Type")
radar_features = [
    "Lighting Points (Optimized)", "HVAC Load Points (Optimized)",
    "Indoor Temperature (°C) (Optimized)", "Number of Plugs (Optimized)"
]
radar_df = df_filtered.groupby("Building Type")[radar_features].mean().reset_index()

radar_fig = go.Figure()
for i, row in radar_df.iterrows():
    radar_fig.add_trace(go.Scatterpolar(
        r=row[radar_features].values,
        theta=radar_features,
        fill='toself',
        name=row["Building Type"]
    ))
radar_fig.update_layout(
    polar=dict(
        radialaxis=dict(
            visible=True,
            tickfont=dict(color='white')  # Make radial axis numbers white
        ),
        angularaxis=dict(
            tickfont=dict(color='white')  # Make category labels white too
        )
    ),
    font=dict(color='white'),  # Ensures title and legend text also visible
    paper_bgcolor='rgba(0,0,0,0)',  # Matches dark theme
    plot_bgcolor='rgba(0,0,0,0)',   # Matches dark theme
    showlegend=True,
    title="Average Optimized Control Parameters by Building Type",
    title_x=0.5
)
st.plotly_chart(radar_fig, use_container_width=True)

st.markdown("### 🔻 Energy Reduction Gap Over Time")
df_filtered["Date"] = df_filtered["timestamp"].dt.date
df_filtered["Energy Gap"] = df_filtered["Original Energy (kWh)"] - df_filtered["Optimized Energy (kWh)"]
gap_trend = df_filtered.groupby(["Date", "Building Type"])["Energy Gap"].mean().reset_index()

fig_gap = px.line(
    gap_trend,
    x="Date",
    y="Energy Gap",
    color="Building Type",
    title="Average Daily Energy Reduction (Original - Optimized)",
    markers=True,
    color_discrete_sequence=px.colors.qualitative.Dark24
)
fig_gap.update_layout(title_x=0.5, yaxis_title="Energy Reduction (kWh)")
st.plotly_chart(fig_gap, use_container_width=True)
