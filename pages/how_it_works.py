import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import pandas as pd


# Columns required for forward model
forward_columns = {
    "lighting": "Lighting Points",
    "hvac": "HVAC Load Points",
    "plug": "Number of Smart Plugs",
    "indoor_temp": "Indoor Temperature (°C)",
    "outdoor_temp": "Outdoor Temperature (°C)",
    "humidity": "Humidity (%)",
    "occupancy": "Occupancy Rate (%)",
    "size": "Building Size (m²)",
    "age": "Building Age (Years)",
    "equip_age": "Equipment Age (Years)",
    "iot": "IoT Sensor Density (%)",
    "water": "Water Usage (Litres)",
    "insulation": "Insulation Score (1–10)",
    "thermal_comfort": "Thermal Comfort Index (1–10)",
    "solar": "Solar Irradiance (W/m²)",
    "grid": "Grid Stability Index",
    "voltage": "Voltage Stability Index",
    "power_factor": "Power Factor"
}

# Create empty template with correct headers
df_forward = pd.DataFrame(columns=forward_columns.keys())
df_forward.rename(columns=forward_columns, inplace=True)

# Save to file
df_forward.to_excel("sample_inputs_forward.xlsx", index=False)


# Inverse model requires same input columns + energy reduction target
inverse_columns = {
    **forward_columns,
    "target_reduction": "Target Energy Reduction (%)"
}

# Create empty template with correct headers
df_inverse = pd.DataFrame(columns=inverse_columns.keys())
df_inverse.rename(columns=inverse_columns, inplace=True)

# Save to file
df_inverse.to_excel("inverse_template.xlsx", index=False)


st.set_page_config(page_title="How Inverse-Forward Loop Works", layout="centered")
st.markdown("<style>body { color: #EDEDED; background-color: #0E1117; }</style>", unsafe_allow_html=True)

col_back, _ = st.columns([1, 9])
with col_back:
    if st.button("⬅ Back", use_container_width=True):
        st.switch_page("pages/home.py")
# ========================
#  Downloadable Templates for Batch Input
# ========================
st.markdown("""
## 📥 Downloadable Excel Templates for Batch Optimization

To perform **batch energy predictions or optimizations**, use the templates provided below. These templates are pre-formatted with the **correct parameter names and expected units**, ensuring compatibility with our system.

💡 **Why use the templates?**  
Our models require specific features like:
- `lighting` (in lighting points)  
- `hvac` (HVAC load points)  
- `indoor_temp` (in °C), `humidity` (in %)  
- `size` (in m²), `water` (in litres), etc.  
Using the template avoids data format issues and lets you customize input rows for your buildings.

### 📄 Choose Your Template:
""", unsafe_allow_html=True)

col_forward, col_inverse = st.columns(2)

with col_forward:
    with open("sample_inputs_forward.xlsx", "rb") as f:
        st.download_button(
            label="📊 Download Forward Model Template",
            data=f,
            file_name="sample_inputs_forward.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    st.markdown("Use this to **predict energy** for multiple buildings based on their current settings.")

with col_inverse:
    with open("inverse_template.xlsx", "rb") as f:
        st.download_button(
            label="⚡ Download Inverse Optimization Template",
            data=f,
            file_name="inverse_template.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    st.markdown("Use this to **optimize control settings** for energy reduction across buildings.")

# ========================
#  Section 1: Introduction - NOW IN EXPANDER
# ========================
with st.expander("🧭 What is Forward & Inverse Modeling?", expanded=True):
    st.markdown("""
    <div style='font-size: 16px; line-height: 1.7;'>
        Our system uses two intelligent models that work together:
        <ul>
            <li><b>🔮 Forward Model</b>: Predicts energy consumption based on current settings.</li>
            <li><b>🧠 Inverse Model</b>: Optimizes those settings to meet a desired energy goal.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

# ========================
#  Section 2: Deep Dive into AI Logic
# ========================
with st.expander("🧠 The AI Behind the Models", expanded=False):
    st.markdown("""
    ### Forward Model Architecture
    Our forward model uses a **Random Forest** and **XGboost** algorithm trained on thousands of building energy patterns:
    
    **Input Features (27+ parameters):**
    - **Physical**: Building size, age, equipment age, insulation quality
    - **Environmental**: Indoor/outdoor temperature, humidity, solar irradiance
    - **Operational**: Lighting points, HVAC load, plug usage, occupancy rate
    - **Technical**: IoT sensor density, voltage stability, power factor
    
    **How it Works:**
    1. **Feature Engineering**: Raw inputs are converted to intensity ratios (per m²)
    2. **Tree Ensemble**: 100+ decision trees vote on energy prediction
    3. **Log Transformation**: Model predicts log(energy) for better accuracy
    4. **Real-world Scaling**: Final prediction scaled to actual building size
    """)

# ========================
#  Section 3: Optimization Algorithm Deep Dive
# ========================
with st.expander("⚙️ Inverse Optimization Algorithm", expanded=False):
    st.markdown("""
    ### Differential Evolution Optimization
    
    Our inverse model uses **Differential Evolution** - a genetic algorithm perfect for complex energy optimization:
    
    **Why Differential Evolution?**
    -  **Perfect match for RF/XGBoost**: Our forward model is tree-based and non-differentiable. **DE is gradient-free**, so it works even when the objective is rugged, discontinuous, or noisy.
    - **Global Search**: Avoids getting stuck in local minima
    - **Constraint Handling**: Respects physical limits (temperature ranges, equipment capacity)
    - **Multi-objective**: Balances energy reduction with minimal control changes
    
    **The Optimization Process:**
    """)
    
    # Create FIXED optimization flowchart
    fig_opt = go.Figure()
    
    # Define steps and positions more clearly
    steps = ["Initial\nPopulation", "Mutation", "Crossover", "Selection", "Convergence\nCheck"]
    x_pos = [0, 1, 2, 3, 4]
    y_pos = [0, 0, 0, 0, 0]
    
    # Add circles/nodes with better visibility
    fig_opt.add_trace(go.Scatter(
        x=x_pos, 
        y=y_pos,
        mode='markers+text',
        marker=dict(
            size=120,  # Increased size
            color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7'],
            line=dict(width=3, color='white')  # White border for better visibility
        ),
        text=steps,
        textposition="middle center",
        textfont=dict(color="black", size=12, family="Arial Black"),  # Black text, larger font
        showlegend=False,
        hoverinfo='text',
        hovertext=[f"Step {i+1}: {step}" for i, step in enumerate(steps)]
    ))
    
    # Add arrows between steps with better visibility
    for i in range(len(x_pos)-1):
        fig_opt.add_annotation(
            x=x_pos[i+1] - 0.15,  # Adjust arrow position
            y=y_pos[i+1],
            ax=x_pos[i] + 0.15,   # Adjust arrow start
            ay=y_pos[i],
            xref='x', yref='y', 
            axref='x', ayref='y',
            arrowhead=3,          # Larger arrowhead
            arrowsize=2,          # Larger arrow
            arrowwidth=4,         # Thicker arrow
            arrowcolor="cyan",    # Bright color
            bgcolor="rgba(0,0,0,0.7)",  # Semi-transparent background
            bordercolor="white",
            borderwidth=1
        )
    
    # Add a feedback arrow from last to first step
    fig_opt.add_annotation(
        x=x_pos[0],
        y=y_pos[0] + 0.5,
        ax=x_pos[-1],
        ay=y_pos[-1] + 0.5,
        xref='x', yref='y', 
        axref='x', ayref='y',
        arrowhead=3,
        arrowsize=2,
        arrowwidth=3,
        arrowcolor="orange",
        text="Iterate until convergence",
        textangle=0,
        font=dict(color="orange", size=10)
    )
    
    fig_opt.update_layout(
        title={
            'text': "Differential Evolution Optimization Flow",
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16, 'color': 'white'}
        },
        paper_bgcolor="#0E1117",
        plot_bgcolor="#1E1E1E",  # Slightly lighter background
        font=dict(color="white"),
        showlegend=False,
        xaxis=dict(
            showgrid=True, 
            gridcolor='rgba(255,255,255,0.1)',
            showticklabels=False, 
            zeroline=False,
            range=[-0.5, 4.5]
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(255,255,255,0.1)', 
            showticklabels=False, 
            zeroline=False,
            range=[-1, 1]
        ),
        height=400,  # Increased height
        margin=dict(l=50, r=50, t=80, b=50)
    )
    st.plotly_chart(fig_opt, use_container_width=True)
    
    # Alternative: Simple step-by-step breakdown
    st.markdown("#### 📋 Step-by-Step Process:")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **🎯 Step 1-2: Initialize & Mutate**
        - Create random population of solutions
        - Generate new candidates through mutation
        - Each candidate = set of control values
        """)
    
    with col2:
        st.markdown("""
        **🔄 Step 3-4: Crossover & Select**
        - Combine good solutions (crossover)
        - Evaluate fitness using Forward Model
        - Keep best performing candidates
        """)
    
    with col3:
        st.markdown("""
        **✅ Step 5: Check Convergence**
        - Test if target energy is reached
        - Verify solution stability
        - Return optimized control settings
        """)
    
# ========================
#  Section 4: SHAP Explainability (REPLACED BLOCK)
# ========================
with st.expander("🔬 Explainable AI with SHAP", expanded=False):
    st.markdown("""
    ### Why Explainability Matters
    Energy optimization isn't just about numbers — you need to understand **WHY** changes work.

    **SHAP (SHapley Additive exPlanations)** breaks down each prediction:
    - **Feature Attribution**: how much each control contributed to energy change  
    - **Direction Impact**: whether a feature increased (↗️) or decreased (↘️) energy  
    - **Magnitude**: the strength of the feature's influence
    """)

    # ---  Demo Optimization Summary (now BEFORE the SHAP chart) ---
    st.markdown("#### 🧪 Example Optimization Summary (Demo)")

    orig_energy = 100.0
    target_reduction = 15  # %
    target_energy = orig_energy * (1 - target_reduction/100)
    optimized_energy = 84.2  # meets target (<= 85.0)

    # Before/After controls (ensure Indoor Temp increases)
    controls_before = {
        "Lighting Points": 120,
        "HVAC Load Points": 40,
        "Indoor Temperature (°C)": 20.0,
        "Smart Plugs": 30,
        "Water Usage (L/day)": 18.0,
    }
    controls_after = {
        "Lighting Points": 90,        # down
        "HVAC Load Points": 37,       # slightly down
        "Indoor Temperature (°C)": 22.0,  # up (to support your statement)
        "Smart Plugs": 24,            # down
        "Water Usage (L/day)": 12.0   # down
    }

    # Headline metrics
    c1, c2, c3 = st.columns(3)
    c1.metric("Original Energy", f"{orig_energy:.1f} kWh")
    c2.metric("Target Energy", f"{target_energy:.1f} kWh", f"-{target_reduction}%")
    c3.metric("Optimized Energy", f"{optimized_energy:.1f} kWh",
              f"{optimized_energy - target_energy:+.1f} vs target")

    # Comparison table
    rows = []
    for k, unit in [
        ("Lighting Points", ""),
        ("HVAC Load Points", ""),
        ("Indoor Temperature (°C)", "°C"),
        ("Smart Plugs", ""),
        ("Water Usage (L/day)", "L/day"),
    ]:
        b = controls_before[k]
        a = controls_after[k]
        delta = a - b
        if unit == "":
            delta_str = f"{int(delta):+d}"
        elif unit == "°C":
            delta_str = f"{delta:+.1f} {unit}"
        else:
            delta_str = f"{delta:+.1f} {unit}"
        rows.append([k, b, a, delta_str])

    df_demo = pd.DataFrame(rows, columns=["Feature", "Before", "After", "Δ Change"])
    st.table(df_demo)

    st.caption(
        "Note: Indoor temperature increased from 20.0 °C to 22.0 °C which, in this context, raises heating/cooling demand. "
        "Other reductions (lighting, plugs, water, HVAC) more than offset it, so total energy still drops. "
        "This matches the SHAP bar where Indoor Temp shows a positive contribution to energy."
    )

    st.markdown("---")

    # ---  Sample SHAP Analysis (after the demo summary) ---
    st.markdown("#### 📊 Sample SHAP Analysis")

    features_shap = ['Lighting Points', 'HVAC Load', 'Indoor Temp', 'Smart Plugs', 'Water Usage']
    shap_values = [-0.15, -0.08, 0.05, -0.12, -0.03]  # Indoor Temp is positive
    colors = ['red' if x < 0 else 'green' for x in shap_values]

    fig_shap = go.Figure(go.Bar(
        x=shap_values,
        y=features_shap,
        orientation='h',
        marker_color=colors,
        text=[f"{x:+.3f}" for x in shap_values],
        textposition='outside'
    ))
    fig_shap.add_vline(x=0, line_dash="dash", line_color="white")
    fig_shap.update_layout(
        title="SHAP Feature Impact Analysis",
        xaxis_title="Impact on Energy Prediction",
        yaxis_title="Control Features",
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(color="white"),
        height=400
    )
    st.plotly_chart(fig_shap, use_container_width=True)

    st.markdown("""
    **Reading SHAP Values:**  
    Red bars (left) indicate features that helped reduce energy. Green bars (right) indicate features that added to energy in this scenario.  
    The bar length shows impact strength. Here, **Indoor Temp** is green and to the right, aligning with the demo where increasing it added energy, even though the overall plan still met the target through other reductions.
    """)
    st.markdown("""
    <div style="border-left:4px solid #4ECDC4;padding:0.9rem 1rem;background:#10212b;border-radius:8px;margin:0.5rem 0;line-height:1.6;">
    <b>Understand How Explainable AI works </b><br>
    1) Impact value tells you if a setting pushed energy <i>up or down in this scenario</i>, not whether the setting is good or bad overall.<br>
    2) Controls interact, so one slider can show a <b>positive</b> impact even when total energy falls because other changes reduce more.<br>
    3) Context matters: weather and starting conditions can flip the sign, for e.g., Raising indoor temperature on a cold day increases heating load, so Impact Value is positive. On a hot day, raising indoor temperature can ease cooling, so Impact Value is negative.<br>
    Positive Impact Value means this setting pushed the prediction higher given the final combination of controls.
    Because controls interact and conditions change, the same slider can help or hurt depending on context.
    One control can push energy up while others pull it down more. Total energy still drops overall, but that single control shows a positive Impact Value bar.
    </div>
    """, unsafe_allow_html=True)



# ============================== 
# Section 5: Enhanced How to Use Guide
# ==============================
with st.expander("📘 Complete Usage Guide", expanded=True):
    st.markdown("""
    <style>
        ul li { margin-bottom: 0.75rem; }
        .substep { margin-left: 1.2rem; color: #AAAAAA; font-size: 0.93rem; }
        .pro-tip { background-color: #1e3d59; padding: 1rem; border-radius: 8px; margin: 1rem 0; border-left: 4px solid #4ECDC4; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    ### 🔮 Forward Prediction Workflow:
    <ul>
        <li><b>Step 1:</b> Navigate to <code>Residential/Commercial/Industrial → Forward Model</code></li>
        <li><b>Step 2:</b> Input current building parameters:
            <ul class="substep">
                <li>Physical: Size, age, equipment age</li>
                <li>Environmental: Indoor/outdoor temperature, humidity</li>
                <li>Operational: Lighting points, HVAC load, occupancy</li>
            </ul>
        </li>
        <li><b>Step 3:</b> Click <b>🔎 Predict</b> for instant energy estimation</li>
        <li><b>Step 4:</b> Download comprehensive Word report including:
            <ul class="substep">
                <li>⚡ Predicted energy consumption in kWh</li>
                <li>🚨 Anomaly flags for unusual input values</li>
                <li>📈 Feature impact analysis and recommendations</li>
            </ul>
        </li>
        <li><b>Step 5:</b> For bulk analysis, upload Excel file for batch processing</li>
    </ul>

    <div class="pro-tip">
        <b>💡 Pro Tip:</b> Use Forward Model first to establish your energy baseline before attempting optimization!
    </div>

    ### 🧠 Inverse Optimization Workflow:
    <ul>
        <li><b>Step 1:</b> Set your energy reduction target (5%, 10%, 15%, or 20%)</li>
        <li><b>Step 2:</b> Input current building conditions (same as Forward Model)</li>
        <li><b>Step 3:</b> Click <b>⚡ Optimize</b> to run the optimization algorithm</li>
        <li><b>Step 4:</b> Review optimization results:
            <ul class="substep">
                <li>🎯 Target vs. achieved energy reduction</li>
                <li>🛠️ Before/after control adjustments</li>
                <li>📊 SHAP explainability analysis</li>
            </ul>
        </li>
        <li><b>Step 5:</b> Download detailed optimization report with:
            <ul class="substep">
                <li>⚡ Complete energy analysis (baseline → target → optimized)</li>
                <li>🔧 Control change summary with delta values</li>
                <li>📊 Visual SHAP impact charts</li>
                <li>🧠 Human-readable explanations for each adjustment</li>
            </ul>
        </li>
    </ul>

    <div class="pro-tip">
        <b>⚠️ Important:</b> Optimization respects physical constraints. If target reduction is too aggressive, the algorithm will find the best possible compromise.
    </div>

    ### 📊 Advanced Features:
    <ul>
        <li><b>📂 Batch Processing:</b> Upload Excel files for multiple building analysis</li>
        <li><b>📜 History Tracking:</b> All optimizations are saved with timestamps</li>
        <li><b>🔍 Result Filtering:</b> Filter history by manual input vs. Excel upload</li>
        <li><b>📈 Trend Analysis:</b> Compare optimization results over time</li>
    </ul>
    """, unsafe_allow_html=True)


## Section 6: Enhanced Loop Explanation
with st.expander("🔁 The Complete Forward-Inverse Loop", expanded=False):
    st.markdown("""
    ### The Intelligent Energy Management Cycle
    
    Our system creates a **closed-loop optimization cycle** that continuously improves building energy efficiency:
    """)
    
    # Enhanced circular flowchart
    fig_enhanced_loop = go.Figure()
    
    # Define loop steps with more detail
    loop_steps = [
        "1. Assess Current State",
        "2. Set Reduction Target", 
        "3. Optimize Controls",
        "4. Validate Results",
        "5. Explain Changes",
        "6. Implement & Monitor"
    ]
    
    step_details = [
        "(Forward Model)",
        "(User Input)",
        "(Inverse Model)",
        "(Forward Model)",
        "(SHAP Analysis)",
        "(Real World)"
    ]
    
    # Create circular layout with proper coordinates
    n_steps = len(loop_steps)
    angles = np.linspace(0, 2*np.pi, n_steps, endpoint=False)
    
    # Adjust starting angle to put first step at top
    angles = angles + np.pi/2
    
    # Calculate positions for circular layout
    radius = 1
    x_coords = [radius * np.cos(angle) for angle in angles]
    y_coords = [radius * np.sin(angle) for angle in angles]
    
    # Colors for each step
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
    
    # Add circular flow arrows
    for i in range(n_steps):
        next_i = (i + 1) % n_steps
        fig_enhanced_loop.add_annotation(
            ax=x_coords[i], ay=y_coords[i],
            x=x_coords[next_i], y=y_coords[next_i],
            arrowhead=2, arrowsize=1, arrowwidth=2,
            arrowcolor="rgba(255,255,255,0.6)",
            showarrow=True
        )
    
    # Add step circles
    fig_enhanced_loop.add_trace(go.Scatter(
        x=x_coords,
        y=y_coords,
        mode='markers+text',
        marker=dict(
            size=120,
            color=colors,
            line=dict(width=3, color='white')
        ),
        text=[f"{step}<br>{detail}" for step, detail in zip(loop_steps, step_details)],
        textfont=dict(size=10, color='white'),
        textposition='middle center',
        showlegend=False,
        hovertemplate='<b>%{text}</b><extra></extra>'
    ))
    
    # Update layout
    fig_enhanced_loop.update_layout(
        xaxis=dict(
            visible=False,
            range=[-1.5, 1.5]
        ),
        yaxis=dict(
            visible=False,
            range=[-1.5, 1.5],
            scaleanchor="x",
            scaleratio=1
        ),
        plot_bgcolor="#0E1117",
        paper_bgcolor="#0E1117",
        showlegend=False,
        font=dict(color="white"),
        title={
            'text': "Complete Energy Optimization Loop",
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': 'white'}
        },
        height=500,
        margin=dict(l=50, r=50, t=80, b=50)
    )
    
    st.plotly_chart(fig_enhanced_loop, use_container_width=True)
    
    st.markdown("""
    ### 🔄 Loop Details:
    
    **Phase 1 - Assessment (Forward Model):**
    - Input current building parameters
    - Generate baseline energy prediction
    - Identify high-consumption areas
    
    **Phase 2 - Target Setting:**
    - Define reduction goals (5-20%)
    - Consider operational constraints
    - Set optimization priorities
    
    **Phase 3 - Optimization (Inverse Model):**
    - Run differential evolution algorithm
    - Find optimal control settings
    - Respect physical and comfort limits
    
    **Phase 4 - Validation (Forward Model):**
    - Predict energy with optimized settings
    - Verify target achievement
    - Calculate actual savings
    
    **Phase 5 - Explanation (SHAP):**
    - Analyze feature contributions
    - Generate human-readable insights
    - Provide implementation guidance
    
    **Phase 6 - Implementation:**
    - Apply optimized settings
    - Monitor real-world performance
    - Iterate for continuous improvement
    """)



