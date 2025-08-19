import streamlit as st
import numpy as np
import pandas as pd
import joblib
import sqlite3
from docx import Document
from docx.shared import Inches
from io import BytesIO
import math
import matplotlib.pyplot as plt
from docx.shared import Pt
from io import BytesIO
import datetime
import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from io import BytesIO
import datetime

# Electricity cost per kWh in SGD
ELECTRICITY_COST_SGD = 0.30

@st.dialog("🔋 Energy Prediction Results")
def show_prediction_popup(prediction_kwh, row_num=None):
    """Display prediction results with cost calculation in a styled popup"""
    cost_sgd = prediction_kwh * ELECTRICITY_COST_SGD
    
    if row_num:
        st.markdown(f"### Row {row_num} Results")
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #0891b2 0%, #0e7490 100%);
        padding: 30px;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 20px 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    ">
        <div style="
            background: rgba(255,255,255,0.15);
            padding: 25px;
            border-radius: 12px;
            margin: 20px 0;
        ">
            <div style="font-size: 1.3em; margin-bottom: 15px; opacity: 0.9;">⚡ Energy Consumption</div>
            <div style="font-size: 3em; font-weight: bold; color: #FFD700; margin: 10px 0;">{prediction_kwh:.2f} kWh</div>
        </div>
        
        <div style="
            background: rgba(255,255,255,0.15);
            padding: 25px;
            border-radius: 12px;
            margin: 20px 0;
        ">
            <div style="font-size: 1.3em; margin-bottom: 15px; opacity: 0.9;">💰 Estimated Cost</div>
            <div style="font-size: 3em; font-weight: bold; color: #90EE90; margin: 10px 0;">S${cost_sgd:.2f}</div>

        </div>
        
        <div style="
            font-size: 0.95em;
            opacity: 0.8;
            margin-top: 25px;
            font-style: italic;
            padding: 15px;
            background: rgba(255,255,255,0.1);
            border-radius: 8px;
        ">
            💡 Cost calculation based on average Singapore electricity rates
        </div>
    </div>
    """, unsafe_allow_html=True)

def generate_prediction_report(input_dict, prediction):
    doc = Document()

    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(16)

    # Title
    heading = doc.add_heading("🏠 Residential Energy Consumption Report", level=1)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Metadata
    p = doc.add_paragraph()
    run = p.add_run(f"📅 Report Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    run.font.size = Pt(9)
    doc.add_paragraph(f"🔋 Estimated Energy Consumption: {prediction:.2f} kWh").bold = True

    # 1. Input Summary
    doc.add_heading("1. Input Parameters", level=2)
    doc.add_paragraph("This section summarizes the parameters provided for the prediction:")

    table = doc.add_table(rows=1, cols=3)
    table.style = 'Table Grid'
    table.autofit = True

    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = "Feature"
    hdr_cells[1].text = "Value"
    hdr_cells[2].text = "Status"

    # Threshold-based flags
    high_features = []
    low_features = []
    notes = {}

    for key, value in input_dict.items():
        flag = "✅ Normal"

        if key == 'lighting' and value > 120:
            flag = "⚠️ High"
            high_features.append("💡 Lighting Points")
            notes["💡 Lighting Points"] = "Lighting load is unusually high, suggesting excessive usage or inefficient lighting."

        elif key == 'hvac' and value > 85:
            flag = "⚠️ High"
            high_features.append("🌡 HVAC Load Points")
            notes["🌡 HVAC Load Points"] = "High HVAC load can indicate inefficient thermal management."

        elif key == 'plug' and value > 2500:
            flag = "⚠️ High"
            high_features.append("🔌 Plug Load (Watts)")
            notes["🔌 Plug Load (Watts)"] = "Plug consumption is unusually high, likely due to many active devices."

        elif key == 'humidity' and value > 90:
            flag = "⚠️ High"
            high_features.append("💧 Humidity Level")
            notes["💧 Humidity Level"] = "High humidity can cause HVAC inefficiency and discomfort."

        elif key == 'water' and value > 100:
            flag = "⚠️ High"
            high_features.append("🚿 Water Usage")
            notes["🚿 Water Usage"] = "High water usage may indicate excessive demand or leakages."

        elif key == 'occupancy' and value < 10:
            flag = "❌ Low"
            low_features.append("👥 Occupancy Rate")
            notes["👥 Occupancy Rate"] = "Low occupancy might signal underutilization of space."

        elif key == 'size' and value < 100:
            flag = "❌ Low"
            low_features.append("🏢 Building Size")
            notes["🏢 Building Size"] = "Small buildings often show inflated per m² consumption."

        elif key == 'equip_age' and value < 1:
            flag = "❌ Low"
            low_features.append("🛠 Equipment Age")
            notes["🛠 Equipment Age"] = "Recently installed equipment may offer improved efficiency."

        elif key == 'indoor_temp' and value < 16:
            flag = "❌ Low"
            low_features.append("🏠 Indoor Temperature")
            notes["🏠 Indoor Temperature"] = "Indoor temperature may be set too low, increasing energy consumption."

        row_cells = table.add_row().cells
        row_cells[0].text = str(key)
        row_cells[1].text = f"{value}"
        row_cells[2].text = flag


    # 2. Feature Impact Section
    doc.add_heading("2. Interpretation & Feature Impact", level=2)

    if not high_features and not low_features:
        doc.add_paragraph("✅ All feature values are within expected operational ranges. No unusual patterns detected.")
    else:
        if high_features:
            doc.add_paragraph("🔺 Features with High Values:")
            for feature in high_features:
                doc.add_paragraph(f"• {feature}\n   → {notes[feature]}")

        if low_features:
            doc.add_paragraph("🔻 Features with Low Values:")
            for feature in low_features:
                doc.add_paragraph(f"• {feature}\n   → {notes[feature]}")

    # 3. Executive Summary
    doc.add_heading("3. Executive Summary", level=2)
    summary = doc.add_paragraph()
    summary.add_run("Based on the input conditions, the building is predicted to consume approximately ").bold = True
    summary.add_run(f"{prediction:.2f} kWh").bold = True
    summary.add_run(" of energy. The highlighted feature deviations may provide actionable insights for potential energy savings and operational improvements.")

    # Export
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

model = joblib.load("best_random_forest_model_residential.joblib")
st.set_page_config(page_title="🏠 Residential Energy AI", layout="wide", initial_sidebar_state="collapsed")

# Advanced CSS Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
        min-height: 100vh;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
    }
    
    .glass-container {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 30px;
        margin: 20px 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
    }
    
    .hero-section {
        text-align: center;
        padding: 40px 0;
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 25px;
        margin: 20px 0;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .hero-title {
        font-family: 'Inter', sans-serif;
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(45deg, #FFD700, #FFA500, #FF6B6B);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 20px;
        text-shadow: 0 4px 8px rgba(0,0,0,0.3);
    }
    
    .hero-subtitle {
        font-family: 'Inter', sans-serif;
        font-size: 1.3rem;
        color: rgba(255, 255, 255, 0.9);
        font-weight: 400;
        margin-bottom: 30px;
    }
    
    .input-section {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 30px;
        margin: 25px 0;
        border: 1px solid rgba(255, 255, 255, 0.15);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
    }
    
    .section-title {
        font-family: 'Inter', sans-serif;
        font-size: 1.8rem;
        font-weight: 600;
        color: white;
        margin-bottom: 25px;
        text-align: center;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }
    
    .stNumberInput > div > div > input {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
        border-radius: 12px !important;
        color: white !important;
        font-weight: 500 !important;
        backdrop-filter: blur(10px) !important;
    }
    
    .stNumberInput > div > div > input:focus {
        border-color: #06b6d4 !important;
        box-shadow: 0 0 0 2px rgba(6, 182, 212, 0.3) !important;
    }
    
    .stNumberInput label {
        color: white !important;
        font-weight: 500 !important;
        font-size: 1.1rem !important;
    }
    
    .predict-button {
        background: linear-gradient(45deg, #06b6d4, #0891b2) !important;
        border: none !important;
        border-radius: 15px !important;
        padding: 15px 40px !important;
        font-size: 1.2rem !important;
        font-weight: 600 !important;
        color: white !important;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2) !important;
        transition: all 0.3s ease !important;
    }
    
    .predict-button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.3) !important;
    }
    
    .result-card {
        background: linear-gradient(135deg, rgba(6, 182, 212, 0.15), rgba(8, 145, 178, 0.05));
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 25px;
        margin: 20px 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
    }
    
    .metric-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(15px);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.2);
        margin: 10px 0;
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #06b6d4;
        margin: 10px 0;
    }
    
    .metric-label {
        font-size: 1.1rem;
        color: rgba(255, 255, 255, 0.8);
        font-weight: 500;
    }
    
    .stFileUploader > div {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 2px dashed rgba(255, 255, 255, 0.3) !important;
        border-radius: 15px !important;
        backdrop-filter: blur(10px) !important;
    }
    
    .stDataFrame {
        background: rgba(255, 255, 255, 0.1) !important;
        border-radius: 15px !important;
        backdrop-filter: blur(10px) !important;
    }
    
    .back-button {
        background: rgba(255, 255, 255, 0.2) !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
        border-radius: 12px !important;
        color: white !important;
        font-weight: 500 !important;
        backdrop-filter: blur(10px) !important;
    }
    
    .floating-card {
        animation: float 6s ease-in-out infinite;
    }
    
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
        100% { transform: translateY(0px); }
    }
    
    .glow-effect {
        box-shadow: 0 0 20px rgba(6, 182, 212, 0.3);
    }
</style>
""", unsafe_allow_html=True)

conn = sqlite3.connect("energy_predictions.db", check_same_thread=False)
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lighting REAL,
    hvac REAL,
    plug REAL,
    reactive REAL,
    pf REAL,
    voltage REAL,
    indoor_temp REAL,
    outdoor_temp REAL,
    solar REAL,
    iot REAL,
    room_energy REAL,
    zonal REAL,
    occupancy REAL,
    humidity REAL,
    grid REAL,
    size REAL,
    age REAL,
    equip_age REAL,
    thermal REAL,
    water REAL,
    carbon REAL,
    insulation REAL,
    local_energy REAL,
    predicted_energy REAL
)
''')
conn.commit()

defaults = {
    "lighting": 50.0, "hvac": 31.41, "plug": 420,
    "indoor_temp": 20.33, "outdoor_temp": 6.64, "solar": 280.75,
    "iot": 49.49, "occupancy": 25.0, "humidity": 63.60,
    "size": 469.23, "age": 30.31, "equip_age": 6.61, "water": 15.46
}

fixed_values = {
    "zonal": 5, "grid": 90, "thermal": 50,
    "carbon": 200.0, "insulation": 7, "local_energy": 590,
    "reactive": 7.50, "pf": 0.94, "voltage": 236.86, "room_energy": 504,
    "solar": 280.75
}

# Prefill latest
c.execute("SELECT * FROM predictions ORDER BY id DESC LIMIT 1")
latest = c.fetchone()
if "input_cache" not in st.session_state:
    st.session_state.input_cache = dict(zip([desc[0] for desc in c.description], latest)) if latest else defaults
latest_dict = st.session_state.input_cache

# Navigation
col_back, col_spacer = st.columns([1, 11])
with col_back:
    if st.button("⬅ Back", key="back_btn", help="Return to main menu"):
        st.switch_page("pages/forward_inverse_selector.py")

# Hero Section
st.markdown("""
<div class="hero-section floating-card">
    <div class="hero-title">🏠 Residential Energy AI</div>
    <div class="hero-subtitle">Advanced Machine Learning Energy Consumption Prediction</div>
    <div style="font-size: 1rem; color: rgba(255, 255, 255, 0.7); margin-top: 15px;">
        Powered by Random Forest Algorithm • Real-time Cost Analysis • Singapore Market Rates
    </div>
</div>
""", unsafe_allow_html=True)

def watts_to_plugs(watts):
    return math.ceil(watts / 75)

def plugs_to_watts(plugs):
    return plugs * 75

# Input Form Section
st.markdown('<div class="section-title">🔧 Building Parameters Configuration</div>', unsafe_allow_html=True)

with st.container():
    with st.form("residential_form", clear_on_submit=False):
        # Environmental Controls
        st.markdown("### 🌡️ Environmental Controls")
        col1, col2, col3 = st.columns(3)
        with col1:
            lighting = st.number_input("💡 Lighting Points", value=int(latest_dict.get("lighting", defaults["lighting"])), step=1, help="Number of lighting fixtures")
            indoor_temp = st.number_input("🏠 Indoor Temperature (°C)", value=defaults["indoor_temp"], help="Target indoor temperature")
        with col2:
            hvac = st.number_input("🌡 HVAC Load Points", value=int(defaults["hvac"]), step=1, help="HVAC system capacity")
            outdoor_temp = st.number_input("☀ Outdoor Temperature (°C)", value=defaults["outdoor_temp"], help="External temperature")
        with col3:
            humidity = st.number_input("💧 Humidity (%)", value=defaults["humidity"], help="Relative humidity level")
            iot = st.number_input("📡 IoT Devices Count", value=int(defaults["iot"]), step=1, help="Connected smart devices")

        st.markdown("---")
        
        # Building Infrastructure
        st.markdown("### 🏢 Building Infrastructure")
        col4, col5, col6 = st.columns(3)
        with col4:
            plug_count = st.number_input("🔌 Number of Plugs", value=watts_to_plugs(defaults["plug"]), step=1, help="Electrical outlets available")
            size = st.number_input("🏢 Building Size (m²)", value=defaults["size"], help="Total floor area")
        with col5:
            occupancy = st.number_input("👥 Occupancy Rate (%)", value=defaults["occupancy"], help="Building utilization rate")
            age = st.number_input("🏗 Building Age (years)", value=defaults["age"], help="Years since construction")
        with col6:
            water = st.number_input("🚿 Water Usage (liters/day)", value=defaults["water"], help="Daily water consumption")
            equip_age = st.number_input("🛠 Equipment Age (years)", value=defaults["equip_age"], help="Average equipment age")

        st.markdown("---")
        
        # Prediction Button
        col_center = st.columns([1, 2, 1])
        with col_center[1]:
            submitted = st.form_submit_button("🚀 Generate AI Prediction", use_container_width=True, type="primary")

# Prediction Logic (unchanged)
if submitted:
    plug = plugs_to_watts(plug_count)
    temp_diff = outdoor_temp - indoor_temp or 1
    age_nonzero = age or 1
    lighting_kwh = lighting * 0.1
    reactive = fixed_values["reactive"]
    pf = fixed_values["pf"]
    voltage = fixed_values["voltage"]
    room_energy = fixed_values["room_energy"]
    solar = fixed_values["solar"]

    df = pd.DataFrame([{
        'HVAC Consumption Intensity (kWh/m²)': hvac / size,
        'Smart Plug Usage Intensity (kWh/m²)': (plug / 1000) / size,
        'Total Subsystem Load Intensity (kWh/m²)': (lighting_kwh + hvac + (plug / 1000)) / size,
        'Zonal Heating/Cooling Intensity (kWh/m²)': (fixed_values["zonal"] * 1.5) / size,
        'IoT Sensor Density': iot / size,
        'Room-Level Energy Intensity (kWh/m²)': (room_energy / 1000) / size,
        'Reactive Power Intensity (kVARh/m²)': reactive / size,
        'Lighting Consumption Intensity (kWh/m²)': lighting_kwh / size,
        'Occupancy Density': (occupancy / 100) / size,
        'Lighting_to_Solar': (lighting_kwh / size) / (solar or 1),
        'Building Size (m²)': size,
        'HVAC_to_TempDiff': (hvac / size) / temp_diff,
        'TempDiff': temp_diff,
        'Thermal Comfort Index': fixed_values["thermal"],
        'Voltage Stability Index': voltage * pf,
        'Indoor Temperature (°C)': indoor_temp,
        'Equipment Age (years)': equip_age,
        'Humidity (%)': humidity,
        'Solar Irradiance (W/m²)': solar,
        'Grid Stability Score': fixed_values["grid"],
        'Outdoor Temperature (°C)': outdoor_temp,
        'Building Age (years)': age_nonzero,
        'Carbon Emission Rate (g CO2/kWh)': fixed_values["carbon"],
        'Insulation Quality Score': fixed_values["insulation"],
        'Water Usage (liters)': water,
        'Energy Production Ratio': (fixed_values["local_energy"] / 1000) / size,
        'Equipment Age Ratio': equip_age / age_nonzero
    }])

    log_pred_full = model.predict(df)[0]
    df_zero = df.copy()
    df_zero["Lighting Consumption Intensity (kWh/m²)"] = 0.0
    df_zero["HVAC Consumption Intensity (kWh/m²)"] = 0.0
    df_zero["Total Subsystem Load Intensity (kWh/m²)"] = (plug / 1000) / size
    df_zero["Lighting_to_Solar"] = 0.0
    df_zero["HVAC_to_TempDiff"] = 0.0
    log_pred_zero = model.predict(df_zero)[0]

    delta = np.expm1(log_pred_full) - np.expm1(log_pred_zero)
    total_pred = round(lighting_kwh + hvac + delta * size, 2)
    cost_sgd = total_pred * ELECTRICITY_COST_SGD

    # Results Display
    st.markdown('<div class="section-title">📊 Prediction Results</div>', unsafe_allow_html=True)
    
    col_result1, col_result2 = st.columns(2)
    with col_result1:
        st.markdown(f"""
        <div class="metric-card glow-effect">
            <div class="metric-label">⚡ Energy Consumption</div>
            <div class="metric-value">{total_pred:.2f} kWh</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col_result2:
        st.markdown(f"""
        <div class="metric-card glow-effect">
            <div class="metric-label">💰 Estimated Cost</div>
            <div class="metric-value">S${cost_sgd:.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    # Download Report Button
    col_center = st.columns([1, 2, 1])
    with col_center[1]:
        # Prepare input summary for report
        input_summary = {
            "lighting": lighting, "hvac": hvac, "plug": plug,
            "indoor_temp": indoor_temp, "outdoor_temp": outdoor_temp,
            "iot": iot, "occupancy": occupancy, "humidity": humidity,
            "size": size, "age": age, "equip_age": equip_age, "water": water
        }
        
        report_doc = generate_prediction_report(input_summary, total_pred)
        st.download_button(
            label="📄 Download Report",
            data=report_doc,
            file_name="Energy_Prediction_Report.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True
        )

    # Database insertion (unchanged)
    c.execute('''
        INSERT INTO predictions (
            lighting, hvac, plug, reactive, pf, voltage, indoor_temp, outdoor_temp,
            solar, iot, room_energy, zonal, occupancy, humidity, grid, size, age,
            equip_age, thermal, water, carbon, insulation, local_energy, predicted_energy
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        lighting, hvac, plug, reactive, pf, voltage, indoor_temp, outdoor_temp,
        solar, iot, room_energy, fixed_values["zonal"], occupancy, humidity, fixed_values["grid"],
        size, age, equip_age, fixed_values["thermal"], water, fixed_values["carbon"],
        fixed_values["insulation"], fixed_values["local_energy"], total_pred
    ))
    conn.commit()

# Batch Upload Section
st.markdown('<div class="section-title">📤 Batch Processing</div>', unsafe_allow_html=True)
st.markdown("### Upload Excel File for Multiple Predictions")
uploaded_file = st.file_uploader("", type=["xlsx"], help="Upload Excel file with building parameters")

from zipfile import ZipFile
import tempfile

if uploaded_file is not None:
    try:
        input_df = pd.read_excel(uploaded_file)
        required_columns = [
            "lighting", "hvac", "plug", "indoor_temp", "outdoor_temp",
            "solar", "iot", "occupancy", "humidity", "size", "age", "equip_age", "water"
        ]
        if not all(col in input_df.columns for col in required_columns):
            st.error(f"❌ Missing required columns. Expected: {required_columns}")
        else:
            st.success(f"✅ Processing {len(input_df)} rows...")
            
            for idx, row in input_df.iterrows():
                size = row["size"]
                temp_diff = row["outdoor_temp"] - row["indoor_temp"] or 1
                age_nonzero = row["age"] or 1
                lighting_kwh = row["lighting"] * 0.1

                df_row = pd.DataFrame([{
                    'HVAC Consumption Intensity (kWh/m²)': row["hvac"] / size,
                    'Smart Plug Usage Intensity (kWh/m²)': (row["plug"] / 1000) / size,
                    'Total Subsystem Load Intensity (kWh/m²)': (lighting_kwh + row["hvac"] + (row["plug"] / 1000)) / size,
                    'Zonal Heating/Cooling Intensity (kWh/m²)': (fixed_values["zonal"] * 1.5) / size,
                    'IoT Sensor Density': row["iot"] / size,
                    'Room-Level Energy Intensity (kWh/m²)': (fixed_values["room_energy"] / 1000) / size,
                    'Reactive Power Intensity (kVARh/m²)': fixed_values["reactive"] / size,
                    'Lighting Consumption Intensity (kWh/m²)': lighting_kwh / size,
                    'Occupancy Density': (row["occupancy"] / 100) / size,
                    'Lighting_to_Solar': (lighting_kwh / size) / (row["solar"] or 1),
                    'Building Size (m²)': size,
                    'HVAC_to_TempDiff': (row["hvac"] / size) / temp_diff,
                    'TempDiff': temp_diff,
                    'Thermal Comfort Index': fixed_values["thermal"],
                    'Voltage Stability Index': fixed_values["voltage"] * fixed_values["pf"],
                    'Indoor Temperature (°C)': row["indoor_temp"],
                    'Equipment Age (years)': row["equip_age"],
                    'Humidity (%)': row["humidity"],
                    'Solar Irradiance (W/m²)': row["solar"],
                    'Grid Stability Score': fixed_values["grid"],
                    'Outdoor Temperature (°C)': row["outdoor_temp"],
                    'Building Age (years)': age_nonzero,
                    'Carbon Emission Rate (g CO2/kWh)': fixed_values["carbon"],
                    'Insulation Quality Score': fixed_values["insulation"],
                    'Water Usage (liters)': row["water"],
                    'Energy Production Ratio': (fixed_values["local_energy"] / 1000) / size,
                    'Equipment Age Ratio': row["equip_age"] / age_nonzero
                }])

                log_pred = model.predict(df_row)[0]
                prediction = round(lighting_kwh + row["hvac"] + np.expm1(log_pred) * size, 2)
                batch_cost = prediction * ELECTRICITY_COST_SGD

                # Batch Results Display
                col_batch1, col_batch2 = st.columns([3, 1])
                with col_batch1:
                    st.markdown(f"""
                    <div class="result-card">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <div style="font-size: 1.2rem; font-weight: 600; color: white; margin-bottom: 10px;">
                                    🏢 Row {idx+1} Results
                                </div>
                                <div style="display: flex; gap: 30px;">
                                    <div>
                                        <div style="color: #FFD700; font-size: 1.5rem; font-weight: 700;">{prediction:.2f} kWh</div>
                                        <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem;">Energy Consumption</div>
                                    </div>
                                    <div>
                                        <div style="color: #90EE90; font-size: 1.5rem; font-weight: 700;">S${batch_cost:.2f}</div>
                                        <div style="color: rgba(255,255,255,0.7); font-size: 0.9rem;">Estimated Cost</div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                with col_batch2:
                    st.download_button(
                        label="📄 Download Report",
                        data=generate_prediction_report({
                            "lighting": row["lighting"], "hvac": row["hvac"], "plug": row["plug"],
                            "indoor_temp": row["indoor_temp"], "outdoor_temp": row["outdoor_temp"],
                            "iot": row["iot"], "occupancy": row["occupancy"], "humidity": row["humidity"],
                            "size": row["size"], "age": row["age"], "equip_age": row["equip_age"],
                            "water": row["water"]
                        }, prediction),
                        file_name=f"Energy_Report_Row{idx+1}.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        key=f"download_row_{idx}",
                        use_container_width=True
                    )

    except Exception as e:
        st.error(f"❌ Failed to process file: {str(e)}")

# Historical Data Section
st.markdown('<div class="section-title">📈 Historical Analytics</div>', unsafe_allow_html=True)

c.execute("SELECT * FROM predictions ORDER BY id DESC")
rows = c.fetchall()

if rows:
    df_saved = pd.DataFrame(rows, columns=[desc[0] for desc in c.description])

    # Columns to display
    display_cols = {
        "lighting": "💡 Lighting", "indoor_temp": "🏠 Indoor Temp", "iot": "📡 IoT Devices",
        "hvac": "🌡 HVAC", "outdoor_temp": "☀ Outdoor Temp", "humidity": "💧 Humidity",
        "plug": "🔌 Plugs", "occupancy": "👥 Occupancy", "water": "🚿 Water Usage",
        "size": "🏢 Size (m²)", "age": "🏗 Age", "equip_age": "🛠 Equipment Age",
        "predicted_energy": "🔋 Energy (kWh)"
    }

    df_saved = df_saved[list(display_cols.keys())].rename(columns=display_cols)

    col_table, col_chart = st.columns([1, 1])

    with col_table:
        st.markdown("### 📊 Prediction History")
        st.dataframe(df_saved, use_container_width=True, height=400)

    with col_chart:
        st.markdown("### 📈 Energy Consumption Trend")

        df_saved_plot = df_saved.copy()
        df_saved_plot["Timestamp"] = pd.date_range(end=pd.Timestamp.today(), periods=len(df_saved_plot))
        timestamps = df_saved_plot["Timestamp"]
        values = df_saved_plot["🔋 Energy (kWh)"]

        fig, ax = plt.subplots(figsize=(10, 6), facecolor='none')
        ax.set_facecolor('none')

        # Modern chart styling
        ax.plot(timestamps, values, color="#FFD700", linewidth=3, marker='o', 
                markersize=8, markerfacecolor='#FF6B6B', markeredgecolor='white', 
                markeredgewidth=2, label="Energy Consumption")
        ax.fill_between(timestamps, values, color="#FFD700", alpha=0.2)

        ax.grid(alpha=0.3, linestyle="--", color='white')
        ax.set_title("Energy Consumption Over Time", fontsize=16, fontweight='bold', 
                    color='white', pad=20)
        ax.set_xlabel("Date", fontsize=12, color='white')
        ax.set_ylabel("Energy (kWh)", fontsize=12, color='white')
        ax.tick_params(axis='x', rotation=45, colors='white')
        ax.tick_params(axis='y', colors='white')

        for spine in ax.spines.values():
            spine.set_color('white')
            spine.set_alpha(0.3)

        plt.tight_layout()
        st.pyplot(fig, transparent=True)

else:
    st.markdown("""
    <div style="text-align: center; padding: 40px; color: rgba(255,255,255,0.8);">
        <div style="font-size: 1.2rem;">
            📊 No historical data available yet.<br>
            Make your first prediction to see analytics here!
        </div>
    </div>
    """, unsafe_allow_html=True)