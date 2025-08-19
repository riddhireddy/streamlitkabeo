import streamlit as st
import numpy as np
import pandas as pd
import joblib
from scipy.optimize import differential_evolution
import sqlite3
from datetime import datetime
import os
import json
from shap_explanations import SHAP_EXPLANATIONS
from docx import Document
from docx.shared import Inches
from io import BytesIO
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

st.set_page_config(page_title="🏭 Industrial Energy AI", layout="wide", initial_sidebar_state="collapsed")

def generate_manual_word_report(user_inputs, delta_map, fixed_values, fig, shap_df, target_energy, baseline_energy, final_energy):
    doc = Document()

    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    # Title
    heading = doc.add_heading("🏠 Industrial Energy Optimization Report", level=1)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Energy Summary
    doc.add_heading("⚡ Energy Reduction Summary", level=2)
    table_energy = doc.add_table(rows=4, cols=2)
    table_energy.style = 'Table Grid'
    table_energy.cell(0, 0).text = "Baseline Energy (kWh)"
    table_energy.cell(0, 1).text = f"{baseline_energy:.2f}"
    table_energy.cell(1, 0).text = "Target Energy (kWh)"
    table_energy.cell(1, 1).text = f"{target_energy:.2f}"
    table_energy.cell(2, 0).text = "Optimized Energy (kWh)"
    table_energy.cell(2, 1).text = f"{final_energy:.2f}"
    table_energy.cell(3, 0).text = "Achieved Reduction (%)"
    table_energy.cell(3, 1).text = f"{100 * (1 - final_energy / baseline_energy):.2f}%"

    # Control Adjustments
    doc.add_heading("🛠 Control Adjustments Summary", level=2)
    table_controls = doc.add_table(rows=1, cols=4)
    table_controls.style = 'Table Grid'
    hdr = table_controls.rows[0].cells
    hdr[0].text = "Feature"
    hdr[1].text = "Before"
    hdr[2].text = "After"
    hdr[3].text = "Δ Change"

    for feat, (before, after) in delta_map.items():
        row = table_controls.add_row().cells
        row[0].text = feat
        row[1].text = f"{before:.2f}"
        row[2].text = f"{after:.2f}"
        row[3].text = f"{after - before:+.2f}"

    # Non-controllable Features
    doc.add_heading("🔒 Fixed User Inputs", level=2)
    table_fixed = doc.add_table(rows=1, cols=2)
    table_fixed.style = 'Table Grid'
    hdr_fixed = table_fixed.rows[0].cells
    hdr_fixed[0].text = "Feature"
    hdr_fixed[1].text = "Value"

    for key in [
        'Outdoor Temperature (°C)', 'IoT Devices Count', 'Occupancy Rate (%)', 'Humidity (%)',
        'Building Size (m²)', 'Building Age (years)', 'Equipment Age (years)', 'Energy Consumption (kWh)'
    ]:
        row = table_fixed.add_row().cells
        row[0].text = key
        row[1].text = str(user_inputs[key])

    # SHAP Plot
    if fig:
        img_stream = BytesIO()
        fig.savefig(img_stream, format='png', dpi=300)
        img_stream.seek(0)
        doc.add_heading("📊 SHAP Feature Impact", level=2)
        doc.add_picture(img_stream, width=Inches(5.5))

    # SHAP Explanations Table
    doc.add_heading("🧠 SHAP Explanation Table", level=2)
    table_shap = doc.add_table(rows=1, cols=4)
    table_shap.style = 'Table Grid'
    hdr = table_shap.rows[0].cells
    hdr[0].text = "Feature"
    hdr[1].text = "Before"
    hdr[2].text = "After"
    hdr[3].text = "Explanation"

    for _, row_ in shap_df.iterrows():
        feat = row_["Feature"]
        shap_val = row_["SHAP Value"]
        before, after = delta_map.get(feat, ("?", "?"))
        change = "increased" if after > before else "reduced" if after < before else "unchanged"
        impact = "up" if shap_val > 0 else "down"
        explanation = SHAP_EXPLANATIONS.get(feat, {}).get(change, {}).get(impact, "Explanation unavailable.")

        row = table_shap.add_row().cells
        row[0].text = feat
        row[1].text = str(before)
        row[2].text = str(after)
        row[3].text = explanation

    output_stream = BytesIO()
    doc.save(output_stream)
    return output_stream.getvalue()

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
    
    .stRadio > div {
        display: flex !important;
        justify-content: center !important;
        flex-direction: row !important;
        align-items: center !important;
    }
    
    .stRadio > div > label {
        color: white !important;
        font-weight: 500 !important;
        margin: 0 15px !important;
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
    
    .floating-card {
        animation: float 6s ease-in-out infinite;
    }
    
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
        100% { transform: translateY(0px); }
    }
</style>
""", unsafe_allow_html=True)

# Navigation
col_back, col_spacer = st.columns([1, 11])
with col_back:
    if st.button("⬅ Back", key="back_btn", help="Return to main menu"):
        st.switch_page("pages/forward_inverse_selector.py")

# Hero Section
st.markdown("""
<div class="hero-section floating-card">
    <div class="hero-title">🏭 Industrial Energy Optimization</div>
    <div class="hero-subtitle">Advanced AI-Powered Energy Efficiency Optimization</div>
    <div style="font-size: 1rem; color: rgba(255, 255, 255, 0.7); margin-top: 15px;">
        Fine-tune your building's energy settings • Achieve optimal performance • Explainable AI insights
    </div>
</div>
""", unsafe_allow_html=True)

mode = "Manual Input"

# Energy Reduction Target Section
st.markdown('<div class="section-title">🎯 Select Energy Reduction Target</div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns([2, 3, 2])
with col2:
    opt_percent = st.radio(
        label="",
        options=[5, 10, 15, 20],
        index=1,
        horizontal=True,
        format_func=lambda x: f"{x}%",
        key="target_percent"
    )

# Cache paths
MANUAL_CACHE_PATH = "cache/ind_manual_inputs.json"
DATASET_CACHE_PATH = "cache/ind_dataset_inputs.json"

def load_cached_inputs(path):
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return {"row_index": 0, "values": None}

def save_cached_inputs(path, row_index, values):
    os.makedirs("cache", exist_ok=True)
    with open(path, "w") as f:
        json.dump({"row_index": row_index, "values": values}, f)

# Utility conversions
def plugs_to_kwh(plug_count): return (plug_count * 75) / 1000
def kwh_to_plugs(kwh): return kwh * 1000 / 75
def points_to_kwh(points): return points * 0.1
def kwh_to_points(kwh): return kwh / 0.1

# Convert intensity (kWh/m²) back to real value using building size
def to_real(intensity, size=None):
    if size is None:
        size = bldg_size  # fallback to global if not provided
    return intensity * size

# Load model and data
model = joblib.load("best_xgboost_model_industrial.joblib")
df = pd.read_csv("data/electricity_consumption_optimization_dataset.csv")
df_ind = df[df['Building Type'] == 'Industrial'].copy()

allowed_negative = ['Indoor Temperature (°C)', 'Outdoor Temperature (°C)']
numeric_cols = df_ind.select_dtypes(include=[np.number]).columns.tolist()
check_cols = [col for col in numeric_cols if col not in allowed_negative]
df_ind = df_ind[(df_ind[check_cols] >= 0).all(axis=1)].reset_index(drop=True)

cache_path = MANUAL_CACHE_PATH if mode == "Manual Input" else DATASET_CACHE_PATH
cached = load_cached_inputs(cache_path)

# Fixed values
fixed_values = {
    "zonal": 5, "grid": 90, "thermal": 50, "carbon": 200.0, "insulation": 7,
    "local_energy": 590, "reactive": 7.50, "pf": 0.94, "voltage": 236.86,
    "room_energy": 504, "solar": 280.75
}

# Baseline values
def baseline_data():
    return {
        'Energy Consumption (kWh)': 57.93,
        'Lighting Points': kwh_to_points(20.53),
        'HVAC Load Points': 31.41,
        'Number of Plugs': kwh_to_plugs(0.42),
        'Indoor Temperature (°C)': 20.33,
        'Outdoor Temperature (°C)': 6.64,
        'IoT Devices Count': 49,
        'Occupancy Rate (%)': 25.0,
        'Humidity (%)': 63.6,
        'Building Size (m²)': 469.23,
        'Building Age (years)': 30.31,
        'Equipment Age (years)': 6.61,
        'Water Usage (liters/day)': 15.46
    }

if mode == "Select from Industrial Dataset":
    row_index = st.number_input(f"Select Industrial Row Index (0 to {len(df_ind)-1}):", 0, len(df_ind)-1, cached["row_index"])
    selected_row = df_ind.iloc[row_index].to_dict()
    st.success(f"Loaded row at timestamp: {selected_row.get('Timestamp', 'N/A')}")
    base = baseline_data()
    for key in base:
        if key not in selected_row:
            selected_row[key] = base[key]
    if cached["values"]:
        selected_row.update(cached["values"])
    is_disabled = True
else:
    selected_row = baseline_data()
    if cached["values"]:
        selected_row.update(cached["values"])
    row_index = 0
    is_disabled = False

st.markdown('<div class="section-title">🔧 Input Current Building Parameters</div>', unsafe_allow_html=True)

with st.form("opt_form"):
    user_inputs = {}
    
    # Define feature groups
    non_controllable_features = [
        'Outdoor Temperature (°C)',
        'IoT Devices Count',
        'Occupancy Rate (%)',
        'Humidity (%)',
        'Building Size (m²)',
        'Building Age (years)',
        'Equipment Age (years)',
        'Energy Consumption (kWh)'
    ]
    
    controllable_features = [
        'Lighting Points',
        'HVAC Load Points',
        'Indoor Temperature (°C)',
        'Number of Plugs',
        'Water Usage (liters/day)',
    ]
    
    int_only_keys = ['Lighting Points', 'HVAC Load Points', 'Number of Plugs', 'IoT Devices Count']
    
    # Create header row with proper alignment - span non-controllable header across first two columns
    header_col1, header_col2 = st.columns([2, 1])  # 2:1 ratio to span first two columns vs third column
    
    with header_col1:
        st.markdown('<div style="text-align: center; font-size: 16px; font-weight: bold; color: #1f77b4; background-color: #f0f8ff; padding: 8px; border-radius: 6px; margin-bottom: 15px; border: 1px solid #d1ecf1;">🔒 Non-Controllable Parameters</div>', unsafe_allow_html=True)
    
    with header_col2:
        st.markdown(
            '<div style="text-align: center; font-size: 16px; font-weight: bold; color: #1f77b4; background-color: #f0f8ff; padding: 8px; border-radius: 6px; margin-bottom: 15px; border: 1px solid #d1ecf1;">⚡ Controllable Parameters</div>',
            unsafe_allow_html=True
        )

    
    # Create 3 columns for the form inputs
    col1, col2, col3 = st.columns(3)
    
    # Column 1: First half of non-controllable features
    with col1:
        for key in non_controllable_features[:4]:  # First 4 features
            default_val = selected_row[key]
            if key in int_only_keys:
                user_inputs[key] = st.number_input(key, value=int(default_val), step=1, format="%d", disabled=is_disabled, key=f"non_ctrl_{key}")
            else:
                user_inputs[key] = st.number_input(key, value=float(default_val), disabled=is_disabled, key=f"non_ctrl_{key}")
    
    # Column 2: Second half of non-controllable features
    with col2:
        for key in non_controllable_features[4:]:  # Last 4 features
            default_val = selected_row[key]
            if key in int_only_keys:
                user_inputs[key] = st.number_input(key, value=int(default_val), step=1, format="%d", disabled=is_disabled, key=f"non_ctrl_{key}")
            else:
                user_inputs[key] = st.number_input(key, value=float(default_val), disabled=is_disabled, key=f"non_ctrl_{key}")
    
    # Column 3: Controllable Features
    with col3:
        for key in controllable_features:
            default_val = selected_row[key]
            if key in int_only_keys:
                user_inputs[key] = st.number_input(key, value=int(default_val), step=1, format="%d", disabled=is_disabled, key=f"ctrl_{key}")
            else:
                user_inputs[key] = st.number_input(key, value=float(default_val), disabled=is_disabled, key=f"ctrl_{key}")

    # Optimize button centered below the form
    st.markdown("<br>", unsafe_allow_html=True)
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])
    with col_btn2:
        submitted = st.form_submit_button("⚡ Optimize", use_container_width=True)

# ----------------------- BATCH OPTIMIZATION SECTION -----------------------
st.markdown('<div class="section-title">📤 Batch Optimization from Excel</div>', unsafe_allow_html=True)

uploaded_file = st.file_uploader("Upload Industrial Excel File (.xlsx)", type=["xlsx"])

if uploaded_file:
    try:
        # Read Excel and clean column names
        batch_df = pd.read_excel(uploaded_file)
        batch_df.columns = batch_df.columns.str.strip()

        # Validate required columns
        required_cols = ['Building Size (m²)', 'Building Age (years)', 'Equipment Age (years)',
                         'Outdoor Temperature (°C)', 'Indoor Temperature (°C)', 'Lighting Points',
                         'Number of Plugs', 'HVAC Load Points', 'IoT Devices Count',
                         'Occupancy Rate (%)', 'Humidity (%)', 'Energy Consumption (kWh)',
                         'Water Usage (liters/day)']

        missing = [col for col in required_cols if col not in batch_df.columns]
        if missing:
            st.error(f"❌ Your Excel file is missing columns: {', '.join(missing)}")
            st.stop()

        st.success(f"✅ Uploaded file with {len(batch_df)} row(s).")
        summary_placeholder = st.empty()


        results = []

        for idx, row in batch_df.iterrows():
            status_placeholder = st.empty()
            status_placeholder.markdown(f"🔄 Processing row {idx + 1}")


            try:
                # Extract base values
                bldg_size = row['Building Size (m²)']
                bldg_age = max(row['Building Age (years)'], 1)
                equip_age = row['Equipment Age (years)']
                temp_diff = row['Outdoor Temperature (°C)'] - row['Indoor Temperature (°C)'] or 1

                lighting_kwh = points_to_kwh(row['Lighting Points'])
                plug_kwh = plugs_to_kwh(row['Number of Plugs'])
                hvac_kwh = row['HVAC Load Points']

                lighting_intensity = lighting_kwh / bldg_size
                smart_intensity = plug_kwh / bldg_size
                zonal_intensity = fixed_values['zonal'] / bldg_size
                hvac_intensity = hvac_kwh / bldg_size

                original_vals = [
                            user_inputs['Indoor Temperature (°C)'],
                            lighting_intensity,
                            smart_intensity,
                            hvac_intensity,
                            user_inputs['Water Usage (liters/day)']
                        ]


                def make_input(x):
                    (indoor_temp, light_int, smart_int, hvac_int, water_usage) = x

                    return pd.DataFrame([{
                        'HVAC Consumption Intensity (kWh/m²)': hvac_int,
                        'Smart Plug Usage Intensity (kWh/m²)': smart_int,
                        'Total Subsystem Load Intensity (kWh/m²)': light_int + smart_int + hvac_int,
                        'Zonal Heating/Cooling Intensity (kWh/m²)': fixed_values['zonal'] / bldg_size,
                        'IoT Sensor Density': user_inputs['IoT Devices Count'] / bldg_size,
                        'Room-Level Energy Intensity (kWh/m²)': fixed_values["room_energy"] / 1000 / bldg_size,
                        'Reactive Power Intensity (kVARh/m²)': fixed_values["reactive"] / bldg_size,
                        'Lighting Consumption Intensity (kWh/m²)': light_int,
                        'Occupancy Density': (user_inputs['Occupancy Rate (%)'] / 100) / bldg_size,
                        'Lighting_to_Solar': light_int / max(fixed_values["solar"], 1),
                        'Building Size (m²)': bldg_size,
                        'HVAC_to_TempDiff': hvac_int / temp_diff,
                        'TempDiff': temp_diff,
                        'Thermal Comfort Index': fixed_values["thermal"],
                        'Voltage Stability Index': fixed_values["voltage"] * fixed_values["pf"],
                        'Indoor Temperature (°C)': indoor_temp,
                        'Equipment Age (years)': equip_age,
                        'Humidity (%)': user_inputs['Humidity (%)'],
                        'Solar Irradiance (W/m²)': fixed_values["solar"],
                        'Grid Stability Score': fixed_values["grid"],
                        'Outdoor Temperature (°C)': user_inputs['Outdoor Temperature (°C)'],
                        'Building Age (years)': bldg_age,
                        'Carbon Emission Rate (g CO2/kWh)': fixed_values["carbon"],
                        'Insulation Quality Score': fixed_values["insulation"],
                        'Water Usage (liters)': water_usage,
                        'Energy Production Ratio': fixed_values["local_energy"] / 1000 / bldg_size,
                        'Equipment Age Ratio': equip_age / bldg_age
                    }])

                def predict_energy(df):
                    return np.expm1(model.predict(df)[0]) * bldg_size

                baseline_energy = row['Energy Consumption (kWh)']
                target_energy = baseline_energy * (1 - opt_percent / 100)

                def objective(x):
                    pred = predict_energy(make_input(x))
                    if pred < target_energy:
                        return 1e6
                    err = pred - target_energy
                    penalty = sum(abs(p1 - p0) / abs(p0) for p1, p0 in zip(x, original_vals) if abs(p0) > 1e-6)
                    return err + 0.2 * penalty

                bounds = [
                    (21, 25),  # Indoor Temperature (°C)
                    (lighting_intensity * 0.5, lighting_intensity),  # Lighting Intensity
                    (smart_intensity * 0.3, smart_intensity),        # Smart Plug Intensity
                    (hvac_intensity * 0.7, hvac_intensity * 1.05),  # HVAC Intensity
                    (5, 20)        # Water Usage (liters)
                    ]


                result = differential_evolution(objective, bounds, seed=42, maxiter=100, popsize=10, tol=1e-5)
                opt = result.x
                final_energy = predict_energy(make_input(opt))
                status_placeholder.empty()

                

                results.append({
                        "Row": idx + 1,
                        "Outdoor Temperature (°C)": row['Outdoor Temperature (°C)'],
                        "IoT Devices Count": row['IoT Devices Count'],
                        "Occupancy Rate (%)": row['Occupancy Rate (%)'],
                        "Humidity (%)": row['Humidity (%)'],
                        "Building Size (m²)": row['Building Size (m²)'],
                        "Building Age (years)": row['Building Age (years)'],
                        "Equipment Age (years)": row['Equipment Age (years)'],
                        "Energy Consumption (kWh)": row['Energy Consumption (kWh)'],
                        "Lighting Points (Original)": row['Lighting Points'],
                        "HVAC Load Points (Original)": row['HVAC Load Points'],
                        "Indoor Temperature (°C) (Original)": row['Indoor Temperature (°C)'],
                        "Number of Plugs (Original)": row['Number of Plugs'],
                        "Water Usage (liters/day) (Original)": row['Water Usage (liters/day)'],
                        "Lighting Points (Optimized)": round(kwh_to_points(opt[1] * bldg_size)),
                        "HVAC Load Points (Optimized)": round(opt[3] * bldg_size),
                        "Indoor Temperature (°C) (Optimized)": round(opt[0], 2),
                        "Number of Plugs (Optimized)": round((opt[2] * bldg_size) * 1000 / 75),
                        "Water Usage (liters/day) (Optimized)": round(opt[4], 2),
                        "Original Energy (kWh)": round(baseline_energy, 2),
                        "Target Energy (kWh)": round(target_energy, 2),
                        "Optimized Energy (kWh)": round(final_energy, 2)
                    })
                conn = sqlite3.connect("industrial_optimization.db")
                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO optimizations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Excel",
                    f"Excel Upload-{datetime.now().strftime('%H%M%S')}-{idx+1}",

                    user_inputs['Outdoor Temperature (°C)'],
                    user_inputs['IoT Devices Count'],
                    user_inputs['Occupancy Rate (%)'],
                    user_inputs['Humidity (%)'],
                    user_inputs['Building Size (m²)'],
                    user_inputs['Building Age (years)'],
                    user_inputs['Equipment Age (years)'],
                    user_inputs['Energy Consumption (kWh)'],
                    user_inputs['Lighting Points'],
                    user_inputs['HVAC Load Points'],
                    user_inputs['Indoor Temperature (°C)'],
                    user_inputs['Number of Plugs'],
                    user_inputs['Water Usage (liters/day)'],

                    round(kwh_to_points(to_real(opt[1]))),
                    round(to_real(opt[3])),
                    round(opt[0], 2),
                    round(to_real(opt[2]) * 1000 / 75),
                    round(opt[4], 2),

                    round(baseline_energy, 2),
                    round(target_energy, 2),
                    round(final_energy, 2)
                ))

                conn.commit()
                conn.close()



            except Exception as e:
                st.error(f"❌ Error in row {idx + 1}: {e}")
                results.append({"Row": idx + 1, "Error": str(e)})

        # Display results
        if results:
            st.markdown('<div class="section-title">✅ Batch Optimization Results</div>', unsafe_allow_html=True)
            result_df = pd.DataFrame(results)
            st.dataframe(result_df)

            st.download_button(
                label="📥 Download Results as CSV",
                data=result_df.to_csv(index=False),
                file_name="batch_optimization_results.csv",
                mime="text/csv"
            )
        # Loading placeholder for control adjustments summary
        summary_placeholder.empty()

        for res in results:
            if "Error" in res:
                continue

            idx = res["Row"] - 1
            row = batch_df.iloc[idx]
            opt = np.array([
                res["Indoor Temperature (°C) (Optimized)"],
                points_to_kwh(res["Lighting Points (Optimized)"]) / row["Building Size (m²)"],
                plugs_to_kwh(res["Number of Plugs (Optimized)"]) / row["Building Size (m²)"],
                res["HVAC Load Points (Optimized)"] / row["Building Size (m²)"],
                res["Water Usage (liters/day) (Optimized)"]
            ])

            bldg_size = row['Building Size (m²)']
            indoor_temp_orig = row['Indoor Temperature (°C)']
            lighting_points_orig = row['Lighting Points']
            plugs_orig = row['Number of Plugs']
            hvac_points_orig = row['HVAC Load Points']
            water_orig = row['Water Usage (liters/day)']

            # === SHAP EXPLAINABILITY ===
            try:
                explainer = joblib.load("shap_explainer_industrial.joblib")
                def make_input_shap(x):
                    return pd.DataFrame([{
                        'HVAC Consumption Intensity (kWh/m²)': x[3],
                        'Smart Plug Usage Intensity (kWh/m²)': x[2],
                        'Total Subsystem Load Intensity (kWh/m²)': x[1] + x[2] + x[3],
                        'Zonal Heating/Cooling Intensity (kWh/m²)': fixed_values['zonal'] / bldg_size,
                        'IoT Sensor Density': row['IoT Devices Count'] / bldg_size,
                        'Room-Level Energy Intensity (kWh/m²)': fixed_values["room_energy"] / 1000 / bldg_size,
                        'Reactive Power Intensity (kVARh/m²)': fixed_values["reactive"] / bldg_size,
                        'Lighting Consumption Intensity (kWh/m²)': x[1],
                        'Occupancy Density': (row['Occupancy Rate (%)'] / 100) / bldg_size,
                        'Lighting_to_Solar': x[1] / max(fixed_values["solar"], 1),
                        'Building Size (m²)': bldg_size,
                        'HVAC_to_TempDiff': x[3] / max((row['Outdoor Temperature (°C)'] - x[0]), 1),
                        'TempDiff': max((row['Outdoor Temperature (°C)'] - x[0]), 1),
                        'Thermal Comfort Index': fixed_values["thermal"],
                        'Voltage Stability Index': fixed_values["voltage"] * fixed_values["pf"],
                        'Indoor Temperature (°C)': x[0],
                        'Equipment Age (years)': row['Equipment Age (years)'],
                        'Humidity (%)': row['Humidity (%)'],
                        'Solar Irradiance (W/m²)': fixed_values["solar"],
                        'Grid Stability Score': fixed_values["grid"],
                        'Outdoor Temperature (°C)': row['Outdoor Temperature (°C)'],
                        'Building Age (years)': row['Building Age (years)'],
                        'Carbon Emission Rate (g CO2/kWh)': fixed_values["carbon"],
                        'Insulation Quality Score': fixed_values["insulation"],
                        'Water Usage (liters)': x[4],
                        'Energy Production Ratio': fixed_values["local_energy"] / 1000 / bldg_size,
                        'Equipment Age Ratio': row['Equipment Age (years)'] / max(row['Building Age (years)'], 1)
                    }])
                
                df_optimized = make_input_shap(opt)
                shap_values = explainer.shap_values(df_optimized)[0]

                shap_df = pd.DataFrame({
                    "Feature": df_optimized.columns,
                    "SHAP Value": shap_values
                })

                controllables = {
                    'Lighting Consumption Intensity (kWh/m²)': 'Lighting Points',
                    'HVAC Consumption Intensity (kWh/m²)': 'HVAC Load Points',
                    'Smart Plug Usage Intensity (kWh/m²)': 'Number of Plugs',
                    'Indoor Temperature (°C)': 'Indoor Temperature (°C)',
                    'Water Usage (liters)': 'Water Usage (liters/day)'
                }

                shap_df = shap_df[shap_df["Feature"].isin(controllables)].copy()
                shap_df["Impact Type"] = shap_df["SHAP Value"].apply(lambda x: "⬆ Increased" if x > 0 else "⬇ Reduced")
                shap_df["Feature"] = shap_df["Feature"].map(controllables)
                shap_df = shap_df.sort_values(by="SHAP Value")

                import matplotlib.pyplot as plt
                import seaborn as sns
                from matplotlib.ticker import FuncFormatter

                fig, ax = plt.subplots(figsize=(10, 5))
                sns.barplot(
                    x='SHAP Value', y='Feature', hue='Impact Type', data=shap_df, dodge=False,
                    palette={'⬆ Increased': 'green', '⬇ Reduced': 'red'}, edgecolor='black', ax=ax
                )
                ax.axvline(0, color='black', linestyle='--')
                ax.set_title(f"Row {res['Row']} – Feature Impact", fontsize=14, weight='bold')
                ax.set_xlabel("Feature Impact on Energy Prediction")
                ax.set_ylabel("")
                ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.4f}"))
                ax.legend(title="Impact Direction", loc='center left', bbox_to_anchor=(1.0, 0.5), frameon=False)
                plt.tight_layout()

            except Exception as e:
                fig = None
                shap_df = pd.DataFrame()
                st.error(f"SHAP Error for Row {res['Row']}: {e}")

            # ========== Expanders Per Row ==========
            st.markdown(f"---\n### 🔍 Row {res['Row']} Results")

            # Section 1: Control Adjustments
            with st.expander("🛠 Control Adjustments Summary", expanded=False):
                # format the BEFORE/AFTER the way you want
                lp_before = int(round(lighting_points_orig))
                lp_after  = int(round(res["Lighting Points (Optimized)"]))

                hvac_before = int(round(hvac_points_orig))
                hvac_after  = int(round(res["HVAC Load Points (Optimized)"]))

                it_before = round(indoor_temp_orig, 1)
                it_after  = round(res["Indoor Temperature (°C) (Optimized)"], 1)

                plugs_before = int(round(plugs_orig))
                plugs_after  = int(round(res["Number of Plugs (Optimized)"]))

                water_before = float(water_orig)
                water_after  = float(res["Water Usage (liters/day) (Optimized)"])

                def line(label, before, after, unit, mode):
                    if mode == "int":
                        delta = after - before
                        st.write(f"{label}: {before:d} → {after:d} (Δ = {delta:+d} {unit})")
                    elif mode == "temp":
                        delta = after - before
                        st.write(f"{label}: {before:.1f} → {after:.1f} (Δ = {delta:+.1f} {unit})")
                    else:
                        delta = after - before
                        st.write(f"{label}: {before:.2f} → {after:.2f} (Δ = {delta:+.2f} {unit})")

                line("💡 Lighting Points", lp_before, lp_after, "points", "int")
                line("🌡 HVAC Load Points", hvac_before, hvac_after, "points", "int")
                line("🌡 Indoor Temperature", it_before, it_after, "°C", "temp")
                line("🔌 Number of Plugs", plugs_before, plugs_after, "plugs", "int")
                line("🚿 Water Usage", water_before, water_after, "L", "float")

            # Section 2: SHAP Bar Plot
            with st.expander("📊 Explainable AI – Feature Impact", expanded=False):
                st.pyplot(fig)
                st.markdown("""
                <div style="
                    border-left: 4px solid #4CAF50;
                    padding: 0.75rem 1rem;
                    background-color: #f1f8e9;
                    border-radius: 6px;
                    margin-top: 1rem;
                    color: #555555;
                    font-size: 15px;
                    line-height: 1.6;
                ">
                    <b>Note:</b> These impact bars show how each control feature contributed to the final energy prediction after optimization. Red bars on the left indicate features that helped reduce energy use, while green bars on the right indicate those that unexpectedly increased consumption. This behavior arises from the interconnected nature of energy systems, where a change in one feature can influence others.
                </div>
                """, unsafe_allow_html=True)

            # Section 3: SHAP Explanation
            with st.expander("🧠 Feature Impact Explanation", expanded=False):
                delta_map = {
                    "Lighting Points": (int(round(lighting_points_orig)),
                                        int(round(res["Lighting Points (Optimized)"]))),
                    "HVAC Load Points": (int(round(hvac_points_orig)),
                                        int(round(res["HVAC Load Points (Optimized)"]))),
                    "Number of Plugs": (int(round(plugs_orig)),
                                        int(round(res["Number of Plugs (Optimized)"]))),
                    "Water Usage (liters/day)": (round(water_orig, 2),
                                                round(res["Water Usage (liters/day) (Optimized)"], 2)),
                    "Indoor Temperature (°C)": (round(indoor_temp_orig, 1),
                                                round(res["Indoor Temperature (°C) (Optimized)"], 1))
                }

                for _, row_ in shap_df.iterrows():
                    feat = row_["Feature"]
                    shap_val = row_["SHAP Value"]
                    before, after = delta_map.get(feat, ("?", "?"))

                    change = "increased" if after > before else "reduced" if after < before else "unchanged"
                    impact = "up" if shap_val > 0 else "down"
                    explanation = SHAP_EXPLANATIONS.get(feat, {}).get(change, {}).get(impact, "Explanation unavailable.")

                    st.markdown(f"""
                    <div style="border-left: 4px solid #2196F3; padding: 0.75rem 1rem; margin-bottom: 1rem; background-color: #ffffff; border-radius: 6px; color: #000000;">
                        <b>{feat}</b><br>
                        Before: <span style="background-color: #0b5394; color: white; padding: 2px 8px; border-radius: 4px;">{before}</span>
                        → After: <span style="background-color: #0b5394; color: white; padding: 2px 8px; border-radius: 4px;">{after}</span><br>
                        Feature Impact: <span style="color:{'green' if shap_val > 0 else 'red'};">{"⬆ Increased" if shap_val > 0 else "⬇ Reduced"}</span><br>
                        <i>{explanation}</i>
                    </div>
                    """, unsafe_allow_html=True)

            # Section 4: Per-row result summary
            # SECTION 4: Optimization History (Works for both Manual and Excel dynamically)
            with st.expander("📜 Previous Optimization History", expanded=False):
                conn = sqlite3.connect("industrial_optimization.db")
                df_hist = pd.read_sql_query("SELECT * FROM optimizations ORDER BY timestamp DESC", conn)
                conn.close()

                # Let user filter by input mode dynamically
                mode_options = ["All", "Manual Input", "Excel Upload"]
                selected_mode = st.selectbox(
                    "🔍 Filter by Input Mode",
                    mode_options,
                    key=f"filter_mode_row_{res['Row']}"
                )

                if selected_mode != "All":
                    df_hist = df_hist[df_hist["input_mode"] == selected_mode]

                # Ensure all target columns are float or int, not bytes
                float_cols = [
                    "Original Energy (kWh)", "Target Energy (kWh)", "Optimized Energy (kWh)",
                    "Lighting Points (Original)", "Lighting Points (Optimized)",
                    "HVAC Load Points (Original)", "HVAC Load Points (Optimized)",
                    "Number of Plugs (Original)", "Number of Plugs (Optimized)",
                    "Water Usage (liters/day) (Original)", "Water Usage (liters/day) (Optimized)",
                    "Indoor Temperature (°C) (Original)", "Indoor Temperature (°C) (Optimized)"
                ]

                for col in float_cols:
                    if col in df_hist.columns:
                        df_hist[col] = pd.to_numeric(df_hist[col], errors='coerce')
                        
                # Format key columns for better readability
                styled_df = df_hist.style.format({
                    "Original Energy (kWh)": "{:.2f}",
                    "Target Energy (kWh)": "{:.2f}",
                    "Optimized Energy (kWh)": "{:.2f}",
                    "Lighting Points (Original)": "{:.0f}",
                    "Lighting Points (Optimized)": "{:.0f}",
                    "HVAC Load Points (Original)": "{:.0f}",
                    "HVAC Load Points (Optimized)": "{:.0f}",
                    "Number of Plugs (Original)": "{:.0f}",
                    "Number of Plugs (Optimized)": "{:.0f}",
                    "Water Usage (liters/day) (Original)": "{:.2f}",
                    "Water Usage (liters/day) (Optimized)": "{:.2f}",
                    "Indoor Temperature (°C) (Original)": "{:.2f}",
                    "Indoor Temperature (°C) (Optimized)": "{:.2f}"
                })

                st.dataframe(styled_df, use_container_width=True)

    except Exception as e:
        st.error(f"❌ Error reading Excel file: {e}")
        status_placeholder.empty()

# Helper: Convert optimization vector to model-ready DataFrame
def make_input(vars):
    (indoor_temp, light_int, smart_int, hvac_int, water_usage) = vars

    return pd.DataFrame([{
        'HVAC Consumption Intensity (kWh/m²)': hvac_int,
        'Smart Plug Usage Intensity (kWh/m²)': smart_int,
        'Total Subsystem Load Intensity (kWh/m²)': light_int + hvac_int + smart_int,
        'Zonal Heating/Cooling Intensity (kWh/m²)': zonal_intensity,
        'IoT Sensor Density': user_inputs['IoT Devices Count'] / bldg_size,
        'Room-Level Energy Intensity (kWh/m²)': fixed_values["room_energy"] / 1000 / bldg_size,
        'Reactive Power Intensity (kVARh/m²)': fixed_values["reactive"] / bldg_size,
        'Lighting Consumption Intensity (kWh/m²)': light_int,
        'Occupancy Density': (user_inputs['Occupancy Rate (%)'] / 100) / bldg_size,
        'Lighting_to_Solar': light_int / max(fixed_values["solar"], 1),
        'Building Size (m²)': bldg_size,
        'HVAC_to_TempDiff': hvac_int / temp_diff,
        'TempDiff': temp_diff,
        'Thermal Comfort Index': fixed_values["thermal"],
        'Voltage Stability Index': fixed_values["voltage"] * fixed_values["pf"],
        'Indoor Temperature (°C)': indoor_temp,
        'Equipment Age (years)': equip_age,
        'Humidity (%)': user_inputs['Humidity (%)'],
        'Solar Irradiance (W/m²)': fixed_values["solar"],
        'Grid Stability Score': fixed_values["grid"],
        'Outdoor Temperature (°C)': user_inputs['Outdoor Temperature (°C)'],
        'Building Age (years)': bldg_age,
        'Carbon Emission Rate (g CO2/kWh)': fixed_values["carbon"],
        'Insulation Quality Score': fixed_values["insulation"],
        'Water Usage (liters)': water_usage,
        'Energy Production Ratio': prod_ratio,
        'Equipment Age Ratio': equip_age / bldg_age
    }])

# Helper: Get energy prediction from model
def predict_energy(df):
    return np.expm1(model.predict(df)[0]) * bldg_size

if submitted:
    save_cached_inputs(cache_path, row_index, user_inputs)

    bldg_size = user_inputs['Building Size (m²)']
    bldg_age = max(user_inputs['Building Age (years)'], 1)
    equip_age = user_inputs['Equipment Age (years)']
    temp_diff = user_inputs['Outdoor Temperature (°C)'] - user_inputs['Indoor Temperature (°C)'] or 1

    lighting_kwh = points_to_kwh(user_inputs['Lighting Points'])
    plug_kwh = plugs_to_kwh(user_inputs['Number of Plugs'])
    hvac_kwh = user_inputs['HVAC Load Points']

    lighting_intensity = lighting_kwh / bldg_size
    smart_intensity = plug_kwh / bldg_size
    hvac_intensity = hvac_kwh / bldg_size
    zonal_intensity = fixed_values["zonal"] / bldg_size
    prod_ratio = fixed_values["local_energy"] / 1000 / bldg_size


    original_vals = [
        user_inputs['Indoor Temperature (°C)'],
        lighting_intensity,
        smart_intensity,
        hvac_intensity,
        user_inputs['Water Usage (liters/day)']
    ]


    def make_input(vars):
        (indoor_temp, light_int, smart_int, hvac_int, water_usage) = vars


        return pd.DataFrame([{
            'HVAC Consumption Intensity (kWh/m²)': hvac_int,
            'Smart Plug Usage Intensity (kWh/m²)': smart_int,
            'Total Subsystem Load Intensity (kWh/m²)': light_int + smart_int + hvac_int,
            'Zonal Heating/Cooling Intensity (kWh/m²)': fixed_values['zonal'] / bldg_size,
            'IoT Sensor Density': user_inputs['IoT Devices Count'] / bldg_size,
            'Room-Level Energy Intensity (kWh/m²)': fixed_values["room_energy"] / 1000 / bldg_size,
            'Reactive Power Intensity (kVARh/m²)': fixed_values["reactive"] / bldg_size,
            'Lighting Consumption Intensity (kWh/m²)': light_int,
            'Occupancy Density': (user_inputs['Occupancy Rate (%)'] / 100) / bldg_size,
            'Lighting_to_Solar': light_int / max(fixed_values["solar"], 1),
            'Building Size (m²)': bldg_size,
            'HVAC_to_TempDiff': hvac_int / temp_diff,
            'TempDiff': temp_diff,
            'Thermal Comfort Index': fixed_values["thermal"],
            'Voltage Stability Index': fixed_values["voltage"] * fixed_values["pf"],
            'Indoor Temperature (°C)': indoor_temp,
            'Equipment Age (years)': equip_age,
            'Humidity (%)': user_inputs['Humidity (%)'],
            'Solar Irradiance (W/m²)': fixed_values["solar"],
            'Grid Stability Score': fixed_values["grid"],
            'Outdoor Temperature (°C)': user_inputs['Outdoor Temperature (°C)'],
            'Building Age (years)': bldg_age,
            'Carbon Emission Rate (g CO2/kWh)': fixed_values["carbon"],
            'Insulation Quality Score': fixed_values["insulation"],
            'Water Usage (liters)': water_usage,
            'Energy Production Ratio': fixed_values["local_energy"] / 1000 / bldg_size,
            'Equipment Age Ratio': equip_age / bldg_age
        }])



    def predict_energy(df):
        return np.expm1(model.predict(df)[0]) * bldg_size

    baseline_energy = user_inputs['Energy Consumption (kWh)']
    target_energy = baseline_energy * (1 - opt_percent / 100)

    def objective(x):
        pred = predict_energy(make_input(x))
        if pred < target_energy:
            return 1e6  # hard penalty if over-optimized
        err = pred - target_energy
        penalty = sum(abs(p1 - p0) / abs(p0) for p1, p0 in zip(x, original_vals) if abs(p0) > 1e-6)
        return err + 0.2 * penalty

    bounds = [
        (21, 25),  # Indoor Temperature (°C)
        (lighting_intensity * 0.5, lighting_intensity),  # Lighting Intensity
        (smart_intensity * 0.3, smart_intensity),        # Smart Plug Intensity
        (hvac_intensity * 0.7, hvac_intensity * 1.05),  # HVAC Intensity
        (5, 20)        # Water Usage (liters)
    ]


    with st.spinner("💡 Optimizing energy usage..."):
        result = differential_evolution(objective, bounds, seed=42, maxiter=100, popsize=10, tol=1e-5)
        opt = result.x
        final_energy = predict_energy(make_input(opt))

    # SHAP Bar Plot – Explainable AI Section
    try:
        explainer = joblib.load("shap_explainer_industrial.joblib")
        df_optimized = make_input(opt)
        shap_values_opt = explainer.shap_values(df_optimized)

        shap_df = pd.DataFrame({
            'Feature': df_optimized.columns,
            'SHAP Value': shap_values_opt[0]
        })

        controllables = {
            'Lighting Consumption Intensity (kWh/m²)': 'Lighting Points',
            'HVAC Consumption Intensity (kWh/m²)': 'HVAC Load Points',
            'Smart Plug Usage Intensity (kWh/m²)': 'Number of Plugs',
            'Indoor Temperature (°C)': 'Indoor Temperature (°C)',
            'Water Usage (liters)': 'Water Usage (liters/day)'
        }

        shap_df = shap_df[shap_df['Feature'].isin(controllables.keys())].copy()
        shap_df['Impact Type'] = shap_df['SHAP Value'].apply(lambda x: '⬆ Increased' if x > 0 else '⬇ Reduced')
        shap_df['Feature'] = shap_df['Feature'].map(controllables)
        shap_df = shap_df.sort_values(by='SHAP Value')

        import matplotlib.pyplot as plt
        import seaborn as sns
        from matplotlib.ticker import FuncFormatter

        fig, ax = plt.subplots(figsize=(10, 5))
        sns.barplot(
            x='SHAP Value', y='Feature', hue='Impact Type', data=shap_df, dodge=False,
            palette={'⬆ Increased': 'green', '⬇ Reduced': 'red'}, edgecolor='black', ax=ax
        )
        ax.axvline(0, color='black', linestyle='--')
        ax.set_title("Impact of Each Control on Predicted Energy", fontsize=14, weight='bold')
        ax.set_xlabel("Feature Impact on Energy Prediction")
        ax.set_ylabel("")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.4f}"))
        ax.legend(title="Impact Direction", loc='center left', bbox_to_anchor=(1.0, 0.5), frameon=False)
        plt.tight_layout()

    except Exception as e:
        st.error(f"SHAP Error: {e}")
        fig = None
        shap_df = pd.DataFrame()

    st.markdown("### ✅ Optimization Results")
    energy_diff = final_energy - target_energy

    tolerance = max(1.0, 0.02 * target_energy)  # 1 kWh or 2% of target
    if (final_energy - target_energy) > tolerance:
        st.success(f"Predicted Energy After Optimization: {final_energy:.2f} kWh (Target: {target_energy:.2f} kWh)")
        st.warning("⚠️ Target Not Fully Achieved. The optimization could not reach the set target. "
                "Some targets may be too ambitious given the fixed conditions. Consider relaxing certain constraints.")
    else:
        st.success(f"Predicted Energy After Optimization: {final_energy:.2f} kWh (Target: {target_energy:.2f} kWh)")

    def to_real(intensity): return intensity * bldg_size

    delta_map = {
            "Lighting Points": (round(user_inputs['Lighting Points']), round(kwh_to_points(to_real(opt[1])))),
            "HVAC Load Points": (round(user_inputs['HVAC Load Points']), round(to_real(opt[3]))),
            "Number of Plugs": (round(user_inputs['Number of Plugs']), round(to_real(opt[2]) * 1000 / 75)),
            "Water Usage (liters/day)": ((user_inputs['Water Usage (liters/day)']), round(opt[4],2)),
            "Indoor Temperature (°C)": (user_inputs['Indoor Temperature (°C)'], round(opt[0], 2))
}
    # --- Generate Word Report and Download Button ---
    doc_bytes = generate_manual_word_report(
        user_inputs=user_inputs,
        delta_map=delta_map,
        fixed_values=fixed_values,
        fig=fig,
        shap_df=shap_df,
        target_energy=target_energy,
        baseline_energy=baseline_energy,
        final_energy=final_energy
    )

    st.download_button(
        label="📄 Download Optimization Report (Word)",
        data=doc_bytes,
        file_name="Manual_Optimization_Report.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


    conn = sqlite3.connect("industrial_optimization.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS optimizations (
        timestamp TEXT,
        input_mode TEXT,
        row_reference TEXT,

        "Outdoor Temperature (°C)" REAL,
        "IoT Devices Count" INTEGER,
        "Occupancy Rate (%)" REAL,
        "Humidity (%)" REAL,
        "Building Size (m²)" REAL,
        "Building Age (years)" REAL,
        "Equipment Age (years)" REAL,
        "Energy Consumption (kWh)" REAL,
        "Lighting Points (Original)" INTEGER,
        "HVAC Load Points (Original)" INTEGER,
        "Indoor Temperature (°C) (Original)" REAL,
        "Number of Plugs (Original)" INTEGER,
        "Water Usage (liters/day) (Original)" REAL,

        "Lighting Points (Optimized)" INTEGER,
        "HVAC Load Points (Optimized)" INTEGER,
        "Indoor Temperature (°C) (Optimized)" REAL,
        "Number of Plugs (Optimized)" INTEGER,
        "Water Usage (liters/day) (Optimized)" REAL,

        "Original Energy (kWh)" REAL,
        "Target Energy (kWh)" REAL,
        "Optimized Energy (kWh)" REAL
    )
    """)

    cursor.execute("""
        INSERT INTO optimizations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Manual Input",
        f"Manual-{datetime.now().strftime('%H%M%S')}",

        user_inputs['Outdoor Temperature (°C)'],
        user_inputs['IoT Devices Count'],
        user_inputs['Occupancy Rate (%)'],
        user_inputs['Humidity (%)'],
        user_inputs['Building Size (m²)'],
        user_inputs['Building Age (years)'],
        user_inputs['Equipment Age (years)'],
        user_inputs['Energy Consumption (kWh)'],
        user_inputs['Lighting Points'],
        user_inputs['HVAC Load Points'],
        user_inputs['Indoor Temperature (°C)'],
        user_inputs['Number of Plugs'],
        user_inputs['Water Usage (liters/day)'],

        round(kwh_to_points(to_real(opt[1]))),
        round(to_real(opt[3])),
        round(opt[0], 2),
        round(to_real(opt[2]) * 1000 / 75),
        round(opt[4], 2),

        round(baseline_energy, 2),
        round(target_energy, 2),
        round(final_energy, 2)
    ))
    conn.commit()
    conn.close()


    conn = sqlite3.connect("industrial_optimization.db")
    df_hist = pd.read_sql_query("SELECT * FROM optimizations ORDER BY timestamp DESC", conn)
    conn.close()

    # SECTION 1: Optimization Control Summary
    with st.expander("🛠 Control Adjustments Summary", expanded=False):
        summary = [
            ("💡 Lighting Points",
            int(user_inputs['Lighting Points']),
            int(kwh_to_points(to_real(opt[1]))),
            "points"),

            ("🌡 HVAC Load Points",
            int(user_inputs['HVAC Load Points']),
            int(to_real(opt[3])),
            "points"),

            ("🌡 Indoor Temperature (°C)",
            user_inputs['Indoor Temperature (°C)'],
            round(opt[0], 2),
            "°C"),

            ("🔌 Number of Plugs",
            int(user_inputs['Number of Plugs']),
            int(to_real(opt[2]) * 1000 / 75),
            "plugs"),

            ("🚿 Water Usage (liters/day)",
            (user_inputs['Water Usage (liters/day)']),
            round(opt[4]),
            "L")
        ]

        for label, before, after, unit in summary:
            delta = after - before
            sign = "+" if delta >= 0 else "−"
            if unit in ["points", "plugs"]:
                delta_fmt = f"{sign}{abs(delta):.0f} {unit}"
            elif unit == "L":
                delta_fmt = f"{sign}{abs(delta):.2f} {unit}"
            else:
                delta_fmt = f"{sign}{abs(delta):.2f} {unit}"

            if unit in ["points", "plugs"]:
                st.write(f"{label}: {before:.0f} → {after:.0f} (Δ = {delta_fmt})")
            elif unit == "L":
                st.write(f"{label}: {before:.2f} → {after:.2f} (Δ = {delta_fmt})")
            else:
                st.write(f"{label}: {before:.2f} → {after:.2f} (Δ = {delta_fmt})")


    # SECTION 2: SHAP Bar Plot + Note
    with st.expander("📊 Explainable AI – Feature Impact", expanded=False):
        st.pyplot(fig)
        st.markdown("""
        <div style="
            border-left: 4px solid #4CAF50;
            padding: 0.75rem 1rem;
            background-color: #f1f8e9;
            border-radius: 6px;
            margin-top: 1rem;
            color: #555555;
            font-size: 15px;
            line-height: 1.6;
        ">
            <b>Note:</b> These impact bars show how each control feature contributed to the final energy prediction after optimization. Red bars on the left indicate features that helped reduce energy use, while green bars on the right indicate those that unexpectedly increased consumption. This behavior arises from the interconnected nature of energy systems, where a change in one feature can influence others.
        </div>
        """, unsafe_allow_html=True)


    # SECTION 3: SHAP Explanation Per Feature
    with st.expander("🧠 Feature Impact Explanation", expanded=False):
            #  Fixed delta_map using display names
        delta_map = {
            "Lighting Points": (round(user_inputs['Lighting Points']), round(kwh_to_points(to_real(opt[1])))),
            "HVAC Load Points": (round(user_inputs['HVAC Load Points']), round(to_real(opt[3]))),
            "Number of Plugs": (round(user_inputs['Number of Plugs']), round(to_real(opt[2]) * 1000 / 75)),
            "Water Usage (liters/day)": (round(user_inputs['Water Usage (liters/day)'], 2),round(opt[4], 2)),
            "Indoor Temperature (°C)": (round(user_inputs['Indoor Temperature (°C)'], 1),round(opt[0], 1))
        }

        # Map SHAP technical features to display labels
        shap_feature_name_map = {
            'Lighting Consumption Intensity (kWh/m²)': "Lighting Points",
            'HVAC Consumption Intensity (kWh/m²)': "HVAC Load Points",
            'Smart Plug Usage Intensity (kWh/m²)': "Number of Plugs",
            'Indoor Temperature (°C)': "Indoor Temperature (°C)",
            'Water Usage (liters)': "Water Usage (liters/day)"
        }

        # SHAP Explanation Rendering
        for _, row in shap_df.iterrows():
            shap_feature = row['Feature'].strip()
            display_feature = shap_feature_name_map.get(shap_feature, shap_feature)
            shap_val = row['SHAP Value']
            before, after = delta_map.get(display_feature, ("?", "?"))

            change = "increased" if after > before else "reduced" if after < before else "unchanged"
            impact = "up" if shap_val > 0 else "down"

            explanation = SHAP_EXPLANATIONS.get(display_feature, {}).get(change, {}).get(impact, "Explanation unavailable.")

            st.markdown(f"""
            <div style="border-left: 4px solid #2196F3; padding: 0.75rem 1rem; margin-bottom: 1rem; background-color: #ffffff; border-radius: 6px; color: #000000;">
                <b>{display_feature}</b><br>
                Before: <span style="background-color: #0b5394; color: white; padding: 2px 8px; border-radius: 4px;">{before}</span>
                → After: <span style="background-color: #0b5394; color: white; padding: 2px 8px; border-radius: 4px;">{after}</span><br>
                Feature Impact: <span style="color:{'green' if shap_val > 0 else 'red'};">{"⬆ Increased" if shap_val > 0 else "⬇ Reduced"}</span><br>
                <i>{explanation}</i>
            </div>
            """, unsafe_allow_html=True)


    # SECTION 4: Optimization History
    # SECTION 4: Optimization History (Works for both Manual and Excel dynamically)
    with st.expander("📜 Previous Optimization History", expanded=False):
        conn = sqlite3.connect("industrial_optimization.db")
        df_hist = pd.read_sql_query("SELECT * FROM optimizations ORDER BY timestamp DESC", conn)
        conn.close()

        # Let user filter by input mode dynamically
        mode_options = ["All", "Manual Input", "Excel Upload"]
        selected_mode = st.selectbox("🔍 Filter by Input Mode", mode_options, key="filter_mode")

        if selected_mode != "All":
            df_hist = df_hist[df_hist["input_mode"] == selected_mode]

        # Ensure all target columns are float or int, not bytes
        float_cols = [
            "Original Energy (kWh)", "Target Energy (kWh)", "Optimized Energy (kWh)",
            "Lighting Points (Original)", "Lighting Points (Optimized)",
            "HVAC Load Points (Original)", "HVAC Load Points (Optimized)",
            "Number of Plugs (Original)", "Number of Plugs (Optimized)",
            "Water Usage (liters/day) (Original)", "Water Usage (liters/day) (Optimized)",
            "Indoor Temperature (°C) (Original)", "Indoor Temperature (°C) (Optimized)"
        ]

        for col in float_cols:
            if col in df_hist.columns:
                df_hist[col] = pd.to_numeric(df_hist[col], errors='coerce')

        # Format key columns for better readability
        styled_df = df_hist.style.format({
            "Original Energy (kWh)": "{:.2f}",
            "Target Energy (kWh)": "{:.2f}",
            "Optimized Energy (kWh)": "{:.2f}",
            "Lighting Points (Original)": "{:.0f}",
            "Lighting Points (Optimized)": "{:.0f}",
            "HVAC Load Points (Original)": "{:.0f}",
            "HVAC Load Points (Optimized)": "{:.0f}",
            "Number of Plugs (Original)": "{:.0f}",
            "Number of Plugs (Optimized)": "{:.0f}",
            "Water Usage (liters/day) (Original)": "{:.2f}",
            "Water Usage (liters/day) (Optimized)": "{:.2f}",
            "Indoor Temperature (°C) (Original)": "{:.2f}",
            "Indoor Temperature (°C) (Optimized)": "{:.2f}"
        })

        st.dataframe(styled_df, use_container_width=True)