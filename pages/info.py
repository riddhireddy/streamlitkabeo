import streamlit as st

st.set_page_config(page_title="📚 Learn - Energy Modeling Help Center", layout="wide")

# Inject CSS styling
st.markdown("""
    <style>
    /* Title gradient - lighter blues */
    .gradient-title {
        font-size: 3em;
        font-weight: bold;
        background: linear-gradient(90deg, #4facfe, #00f2fe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 0.5em 0;
    }

    .subtext {
        text-align: center;
        font-size: 1.2em;
        color: #555;
        margin-top: -1em;
        margin-bottom: 1em;
    }

    hr {
        border: none;
        border-top: 2px solid #4facfe;
        margin-top: 1em;
        margin-bottom: 2em;
    }

    /* Expander header - light blue and bold */
    .streamlit-expanderHeader {
        font-size: 1.1em;
        color: #0099cc !important;
        font-weight: bold;
    }

    /* Glossary term styling */
    .glossary-term {
        font-weight: bold;
        color: #00bfff;
    }

    /* Container padding */
    .main > div {
        padding-left: 2rem;
        padding-right: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Back button
col_back, _ = st.columns([1, 9])
with col_back:
    if st.button("⬅ Back", use_container_width=True):
        st.switch_page("pages/home.py")

# Title and subtitle with gradient styling
st.markdown("<div class='gradient-title'>📚 Learn - Energy Modeling Help Center</div>", unsafe_allow_html=True)
st.markdown("<div class='subtext'>Understand how energy modeling works and explore the role of each feature in your building’s energy performance.</div>", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)


# SECTION 1: How Energy Modeling Works
with st.container():
    st.subheader("⚙️ How Energy Modeling Works")
    st.markdown("""
Energy modeling uses machine learning techniques to predict a building's energy consumption based on various physical, environmental, and operational parameters.  
These models help building managers and residents make data-driven decisions to improve energy efficiency, reduce costs, and ensure comfort and sustainability.
    """)

st.markdown("---")

# SECTION 2: Role of Each Input Feature
with st.container():
    st.subheader("🔍 Role of Each Feature")

    feature_explanations = {
        "Lighting Points": "Number of installed lighting units, affecting electricity consumption directly.",
        "HVAC Load Points": "Represents heating, ventilation, and air conditioning load demand, usually the largest energy consumer.",
        "Number of Plugs": "Wattage drawn from appliances and devices plugged into sockets, including TVs, chargers, etc.",
        "Indoor Temp (°C)": "Maintaining indoor thermal comfort often requires active HVAC control, driving energy use.",
        "Outdoor Temp (°C)": "Affects heating/cooling needs; greater differences between indoor-outdoor temps increase HVAC load.",
        "IoT Devices": "Number of sensors and smart devices installed; increased usage adds to the energy load.",
        "Occupancy (%)": "Percentage of people occupying the building; high occupancy raises lighting, HVAC, and plug load.",
        "Humidity (%)": "Humidity affects perceived comfort and HVAC system performance for dehumidification or humidification.",
        "Building Size (m²)": "Larger buildings generally consume more energy, but intensity per m² helps normalize usage.",
        "Building Age (yrs)": "Older buildings tend to have poorer insulation, outdated systems, and higher energy demands.",
        "Equipment Age (yrs)": "Age of HVAC, lighting, and machinery; older equipment is often less energy efficient.",
        "Water Usage (liters)": "Not directly electric but indicates operational activity; correlates with occupancy and plug load.",
    }

    for feature, explanation in feature_explanations.items():
        with st.expander(f"🔹 {feature}"):
            st.markdown(explanation)


# SECTION 3: FAQs
with st.container():
    st.subheader("❓ Frequently Asked Questions")

    st.markdown("**Why does HVAC dominate energy usage?**")
    st.info("HVAC systems are responsible for maintaining comfortable indoor conditions across varying weather, often running continuously in commercial or residential buildings. This makes them the largest contributor to total energy consumption.")

    st.markdown("**What is the benefit of insulation?**")
    st.info("Better insulation reduces heat loss or gain, minimizing HVAC effort and energy usage.")

    st.markdown("**How does occupancy affect energy modeling?**")
    st.info("Higher occupancy leads to increased use of lighting, plug load, and HVAC, thereby raising total energy consumption.")

    st.markdown("**Can solar irradiance reduce my energy bill?**")
    st.info("Yes, high solar irradiance levels can be harnessed via solar panels to generate local energy and reduce dependency on the grid.")
st.markdown("---")

# SECTION 4: Building Types & Their Energy Profiles
st.markdown("### Building Types & Their Energy Profiles")
st.markdown("_Energy usage patterns vary significantly depending on the type of building. Here's how each category behaves:_")


col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div style='
        background: white;
        border: 1px solid #cce6ff;
        border-radius: 10px;
        padding: 15px;
        height: 100%;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
    '>
        <h4 style='color: #007acc;'>🏠 Residential</h4>
        <ul style='color: #333; padding-left: 1em;'>
            <li>Typically lower total energy consumption</li>
            <li>HVAC and plug load dominate usage</li>
            <li>Varies with occupancy and appliance habits</li>
            <li>Insulation and smart devices reduce energy use</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div style='
        background: white;
        border: 1px solid #cce6ff;
        border-radius: 10px;
        padding: 15px;
        height: 100%;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
    '>
        <h4 style='color: #007acc;'>🏢 Commercial</h4>
        <ul style='color: #333; padding-left: 1em;'>
            <li>Higher energy intensity per m²</li>
            <li>Business hours and equipment drive usage</li>
            <li>Zoning and automation reduce waste</li>
            <li>May include solar or backup systems</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div style='
        background: white;
        border: 1px solid #cce6ff;
        border-radius: 10px;
        padding: 15px;
        height: 100%;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
    '>
        <h4 style='color: #007acc;'>🏭 Industrial</h4>
        <ul style='color: #333; padding-left: 1em;'>
            <li>Highest overall energy consumption</li>
            <li>Heavy machinery and HVAC dominate</li>
            <li>Energy varies by production type</li>
            <li>Efficiency via motors and heat recovery</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
