import streamlit as st
import base64
import os
import time

def get_base64_image(image_path):
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    return None

st.set_page_config(
    page_title="AI Model Selection Hub", 
    layout="wide",
    page_icon="🚀",
    initial_sidebar_state="collapsed"
)

# Initialize session state for animations
if 'page_loaded' not in st.session_state:
    st.session_state.page_loaded = False

# Get building type from session
building_type = st.session_state.get("building_type", "residential")
building_title = building_type.capitalize()

# Enhanced data with icons and advanced descriptions
building_data = {
    "residential": {
        "icon": "🏠",
        "color": "#FF6B6B",
        "gradient": "linear-gradient(135deg, #FF6B6B, #4ECDC4)",
        "description": "Smart homes, apartments, and residential complexes with personalized energy patterns",
        "features": ["HVAC Optimization", "Appliance Management", "Comfort Analytics"],
        "tip": "🎯 Inverse modeling excels at maintaining comfort while reducing consumption"
    },
    "commercial": {
        "icon": "🏢",
        "color": "#4ECDC4",
        "gradient": "linear-gradient(135deg, #4ECDC4, #45B7D1)",
        "description": "Office buildings, retail spaces, and commercial facilities with complex load profiles",
        "features": ["Zone Management", "Peak Load Control", "Occupancy Optimization"],
        "tip": "📊 Forward modeling helps compare energy scenarios across different zones"
    },
    "industrial": {
        "icon": "🏭",
        "color": "#96CEB4",
        "gradient": "linear-gradient(135deg, #96CEB4, #FFEAA7)",
        "description": "Manufacturing plants and industrial facilities with heavy machinery and processes",
        "features": ["Process Optimization", "Equipment Scheduling", "Peak Demand Management"],
        "tip": "⚡ Inverse modeling optimizes equipment cycles and reduces peak demand charges"
    }
}

current_building = building_data.get(building_type, building_data["residential"])

# Advanced CSS with animations and modern design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .main {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%);
        font-family: 'Inter', sans-serif;
    }
    
    .hero-container {
        background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 24px;
        padding: 3rem;
        margin: 2rem auto;
        max-width: 1200px;
        box-shadow: 0 20px 40px rgba(0,0,0,0.3);
        animation: fadeInUp 0.8s ease-out;
    }
    
    .building-badge {
        display: inline-flex;
        align-items: center;
        gap: 12px;
        background: linear-gradient(135deg, rgba(255,255,255,0.15), rgba(255,255,255,0.05));
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
        padding: 16px 32px;
        border-radius: 50px;
        font-size: 1.2rem;
        font-weight: 600;
        color: white;
        margin: 1rem 0;
        animation: pulse 2s infinite;
    }
    
    .model-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 20px;
        padding: 2.5rem;
        margin: 1rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        cursor: pointer;
        position: relative;
        overflow: hidden;
        height: 400px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    
    .model-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
        transition: left 0.6s;
    }
    
    .model-card:hover::before {
        left: 100%;
    }
    
    .model-card:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 25px 50px rgba(0,0,0,0.4);
        border-color: rgba(255,255,255,0.3);
    }
    
    .model-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
        animation: float 3s ease-in-out infinite;
    }
    
    .model-title {
        font-size: 2rem;
        font-weight: 700;
        color: white;
        margin-bottom: 1rem;
        text-align: center;
    }
    
    .model-description {
        color: rgba(255,255,255,0.8);
        font-size: 1rem;
        line-height: 1.6;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    
    .feature-list {
        list-style: none;
        padding: 0;
        margin: 1rem 0;
    }
    
    .feature-item {
        background: rgba(255,255,255,0.1);
        padding: 8px 16px;
        margin: 8px 0;
        border-radius: 20px;
        font-size: 0.9rem;
        color: rgba(255,255,255,0.9);
        text-align: center;
        border: 1px solid rgba(255,255,255,0.1);
    }
    
    .cta-button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        padding: 16px 32px;
        border-radius: 50px;
        color: white;
        font-weight: 600;
        font-size: 1.1rem;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        width: 100%;
        margin-top: auto;
    }
    
    .cta-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 15px 30px rgba(102, 126, 234, 0.4);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    
    .insight-panel {
        background: linear-gradient(135deg, rgba(255,255,255,0.08) 0%, rgba(255,255,255,0.03) 100%);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 16px;
        padding: 2rem;
        margin: 2rem auto;
        max-width: 800px;
        animation: slideInUp 0.6s ease-out 0.3s both;
    }
    
    .back-button {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
        border-radius: 50px;
        padding: 12px 24px;
        color: white;
        font-weight: 500;
        transition: all 0.3s ease;
        margin-bottom: 2rem;
    }
    
    .back-button:hover {
        background: rgba(255,255,255,0.2);
        transform: translateX(-5px);
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInUp {
        from {
            opacity: 0;
            transform: translateY(50px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    .stButton > button {
        display: none;
    }
    
    /* Back button styling */
    div[data-testid="column"]:first-child .stButton > button {
        display: block !important;
        background: rgba(255,255,255,0.1) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(255,255,255,0.2) !important;
        border-radius: 50px !important;
        padding: 12px 24px !important;
        color: white !important;
        font-weight: 500 !important;
        transition: all 0.3s ease !important;
    }
    
    div[data-testid="column"]:first-child .stButton > button:hover {
        background: rgba(255,255,255,0.2) !important;
        transform: translateX(-5px) !important;
    }
    
    div[data-testid="column"] .stButton {
        display: flex;
        justify-content: center;
        margin: 1rem 0;
    }
    
    div[data-testid="column"] .stButton > button {
        display: block !important;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        padding: 16px 32px;
        border-radius: 50px;
        color: white;
        font-weight: 600;
        font-size: 1.1rem;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        width: 200px;
    }
    
    div[data-testid="column"] .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 15px 30px rgba(102, 126, 234, 0.4);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    
    .stExpander {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        margin: 1rem 0;
    }
    
    .stExpander > div > div > div > div {
        color: rgba(255,255,255,0.9);
    }
</style>
""", unsafe_allow_html=True)

# Back button
col_back, _ = st.columns([1, 9])
with col_back:
    if st.button("⬅ Back", key="back_btn"):
        st.switch_page("pages/home.py")

# Hero Section
st.markdown(f"""
<div class="hero-container">
    <div style="text-align: center;">
        <h1 style="font-size: 3.5rem; font-weight: 700; color: white; margin-bottom: 1rem; text-shadow: 0 4px 8px rgba(0,0,0,0.3);">
            🚀 AI Model Selection Hub
        </h1>
        <div class="building-badge">
            <span style="font-size: 1.5rem;">{current_building['icon']}</span>
            <span>{building_title} Building</span>
        </div>
        <p style="font-size: 1.3rem; color: rgba(255,255,255,0.8); max-width: 800px; margin: 1.5rem auto; line-height: 1.6;">
            {current_building['description']}
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

# Model Selection Cards
st.markdown("<div style='margin: 3rem 0;'></div>", unsafe_allow_html=True)

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown(f"""
    <div class="model-card" onclick="document.getElementById('forward_btn').click()">
        <div style="text-align: center;">
            <div class="model-icon">🔮</div>
            <h2 class="model-title">Forward Prediction</h2>
            <p class="model-description">
                Advanced AI-powered energy consumption forecasting. Input your building parameters and get precise energy usage predictions with confidence intervals.
            </p>
            <ul class="feature-list">
                <li class="feature-item">⚡ Real-time Predictions</li>
                <li class="feature-item">📊 Detailed Analytics</li>
                <li class="feature-item">🎯 95% Accuracy Rate</li>
            </ul>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    forward_btn = st.button("Forward Model", key="forward_btn")
    if forward_btn:
        st.switch_page(f"pages/forward_{building_type}.py")

with col2:
    st.markdown(f"""
    <div class="model-card" onclick="document.getElementById('inverse_btn').click()">
        <div style="text-align: center;">
            <div class="model-icon">🎯</div>
            <h2 class="model-title">Inverse Optimization</h2>
            <p class="model-description">
                Intelligent parameter optimization to achieve your energy targets. Set your goals and let AI find the optimal building configuration.
            </p>
            <ul class="feature-list">
                <li class="feature-item">🎯 Goal-Based Optimization</li>
                <li class="feature-item">🔧 Smart Parameter Tuning</li>
                <li class="feature-item">💰 Cost Optimization</li>
            </ul>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    inverse_btn = st.button("Inverse Model", key="inverse_btn")
    if inverse_btn:
        st.switch_page(f"pages/inverse_{building_type}.py")

# Insight Panel
st.markdown(f"""
<div class="insight-panel">
    <div style="text-align: center;">
        <h3 style="color: #4ECDC4; font-size: 1.5rem; margin-bottom: 1rem; font-weight: 600;">
            💡 Expert Recommendation
        </h3>
        <p style="color: rgba(255,255,255,0.9); font-size: 1.1rem; line-height: 1.6;">
            {current_building['tip']}
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

# Advanced Information Sections
with st.expander("🧠 Deep Dive: Model Comparison", expanded=False):
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("""
        **🔮 Forward Prediction Model**
        - **Purpose**: Predict future energy consumption
        - **Input**: Building parameters, weather, occupancy
        - **Output**: Energy usage forecasts with confidence intervals
        - **Best for**: Planning, budgeting, capacity management
        - **Algorithm**: Ensemble of XGBoost, Random Forest, Neural Networks
        """)
    with col_b:
        st.markdown("""
        **🎯 Inverse Optimization Model**
        - **Purpose**: Find optimal parameters for energy targets
        - **Input**: Energy goals, constraints, preferences
        - **Output**: Recommended parameter adjustments
        - **Best for**: Energy reduction, cost optimization
        - **Algorithm**: Genetic Algorithm with ML-guided search
        """)

with st.expander("🎯 Use Case Scenarios", expanded=False):
    scenarios = {
        "residential": [
            "🏠 **Smart Home Optimization**: Reduce monthly bills by 20-25%",
            "🌡️ **Comfort vs Efficiency**: Balance temperature preferences with energy costs",
            "⚡ **Peak Load Management**: Avoid high-demand charges during peak hours",
            "🔋 **Solar Integration**: Optimize solar panel usage and battery storage"
        ],
        "commercial": [
            "🏢 **Office Building Management**: Multi-zone optimization for different departments",
            "🛍️ **Retail Energy Strategy**: Balance customer comfort with operational costs",
            "📊 **Demand Response**: Participate in utility demand response programs",
            "🌿 **Sustainability Goals**: Achieve carbon neutrality targets"
        ],
        "industrial": [
            "🏭 **Manufacturing Efficiency**: Optimize production schedules for energy costs",
            "⚙️ **Equipment Lifecycle**: Predict maintenance needs based on energy patterns",
            "📈 **Process Optimization**: Reduce energy intensity per unit of production",
            "🔄 **Waste Heat Recovery**: Maximize energy recovery from industrial processes"
        ]
    }
    
    for scenario in scenarios.get(building_type, scenarios["residential"]):
        st.markdown(scenario)

# JavaScript for enhanced interactivity
st.markdown("""
<script>
    // Add click handlers for model cards
    document.addEventListener('DOMContentLoaded', function() {
        const cards = document.querySelectorAll('.model-card');
        cards.forEach(card => {
            card.addEventListener('mouseenter', function() {
                this.style.transform = 'translateY(-10px) scale(1.02)';
            });
            card.addEventListener('mouseleave', function() {
                this.style.transform = 'translateY(0) scale(1)';
            });
        });
    });
</script>
""", unsafe_allow_html=True)

# Mark page as loaded for animations
st.session_state.page_loaded = True