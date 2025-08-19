import streamlit as st
import pandas as pd
import joblib

model = joblib.load("random_forest_model.joblib")
scaler = joblib.load("scaler.joblib")

def show_residential_prediction_form():
    st.markdown("""
        <h2 style='text-align: center; color: #2c3e50;'>🏠 Residential Energy Usage Predictor</h2>
        <p style='text-align: center; color: #555;'>Estimate total energy usage (in kWh) based on building features.</p>
    """, unsafe_allow_html=True)

    with st.form("prediction_form"):
        col1, col2 = st.columns(2)

        with col1:
            hvac = st.number_input("🔌 HVAC Consumption (kWh)", min_value=0.0, step=0.1)
            plug = st.number_input("🔌 Smart Plug Usage (kWh)", min_value=0.0, step=0.1)
            light = st.number_input("💡 Lighting Consumption (kWh)", min_value=0.0, step=0.1)
            occupancy = st.number_input("👥 Occupancy Rate (%)", min_value=0.0, max_value=100.0, step=0.1)
            solar = st.number_input("☀️ Solar Irradiance (W/m²)", min_value=0.0, step=1.0)

        with col2:
            out_temp = st.number_input("🌡️ Outdoor Temperature (°C)", step=0.1)
            in_temp = st.number_input("🌡️ Indoor Temperature (°C)", step=0.1)
            bldg_size = st.number_input("🏢 Building Size (m²)", min_value=1.0, step=1.0)
            bldg_age = st.number_input("📆 Building Age (years)", min_value=0.0, step=0.1)

        submitted = st.form_submit_button("📊 Predict Energy Usage")

    if submitted:
        df_raw = pd.DataFrame({
            'HVAC Consumption (kWh)': [hvac],
            'Smart Plug Usage (kWh)': [plug],
            'Lighting Consumption (kWh)': [light],
            'Occupancy Rate (%)': [occupancy],
            'Outdoor Temperature (°C)': [out_temp],
            'Indoor Temperature (°C)': [in_temp],
            'Solar Irradiance (W/m²)': [solar],
            'Building Size (m²)': [bldg_size],
            'Building Age (years)': [bldg_age],
        })

        df_raw['TempDiff'] = df_raw['Outdoor Temperature (°C)'] - df_raw['Indoor Temperature (°C)']
        df_raw['Total Subsystem Load (kWh)'] = df_raw['HVAC Consumption (kWh)'] + df_raw['Smart Plug Usage (kWh)'] + df_raw['Lighting Consumption (kWh)']
        df_raw['HVAC Consumption Intensity (kWh/m²)'] = df_raw['HVAC Consumption (kWh)'] / df_raw['Building Size (m²)']
        df_raw['Smart Plug Usage Intensity (kWh/m²)'] = df_raw['Smart Plug Usage (kWh)'] / df_raw['Building Size (m²)']
        df_raw['Lighting Consumption Intensity (kWh/m²)'] = df_raw['Lighting Consumption (kWh)'] / df_raw['Building Size (m²)']
        df_raw['Total Subsystem Load Intensity (kWh/m²)'] = df_raw['Total Subsystem Load (kWh)'] / df_raw['Building Size (m²)']
        df_raw['Occupancy Density'] = df_raw['Occupancy Rate (%)'] / df_raw['Building Size (m²)']
        df_raw['HVAC_to_TempDiff'] = df_raw['HVAC Consumption Intensity (kWh/m²)'] / df_raw['TempDiff'].replace(0, 1)
        df_raw['Lighting_to_Solar'] = df_raw['Lighting Consumption Intensity (kWh/m²)'] / df_raw['Solar Irradiance (W/m²)'].replace(0, 1)

        df_model_input = df_raw[[
            'HVAC Consumption Intensity (kWh/m²)',
            'Smart Plug Usage Intensity (kWh/m²)',
            'Total Subsystem Load Intensity (kWh/m²)',
            'Lighting Consumption Intensity (kWh/m²)',
            'Occupancy Density',
            'Lighting_to_Solar',
            'Outdoor Temperature (°C)',
            'Indoor Temperature (°C)',
            'TempDiff',
            'HVAC_to_TempDiff',
            'Building Size (m²)',
            'Building Age (years)'
        ]]

        X_scaled = scaler.transform(df_model_input)
        energy_intensity = model.predict(X_scaled)[0]
        total_kwh = energy_intensity * bldg_size

        st.markdown(f"""
        <div class='result-box'>
            <h3>🔋 Predicted Total Energy Usage</h3>
            <p>{total_kwh:.2f} kWh</p>
        </div>
        """, unsafe_allow_html=True)
