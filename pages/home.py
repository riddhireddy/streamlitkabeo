import streamlit as st
import base64
import time

# Check authentication
if 'authenticated' not in st.session_state or not st.session_state.authenticated:
    st.switch_page("auth.py")



# Initialize session state for animations
if 'page_loaded' not in st.session_state:
    st.session_state.page_loaded = False

# Function to read image and convert to base64
def get_base64(file_path):
    try:
        with open(file_path, "rb") as f:
            data = f.read()
        return base64.b64encode(data).decode()
    except FileNotFoundError:
        return None

img_path = "images/building.jpg"
img_base64 = get_base64(img_path)

# Advanced CSS with animations and modern design
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * {{
        font-family: 'Inter', sans-serif;
    }}
    
    .stApp {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #f5576c 75%, #4facfe 100%);
        background-size: 400% 400%;
        animation: gradientShift 15s ease infinite;
        {f'background-image: url("data:image/jpg;base64,{img_base64}");' if img_base64 else ''}
        background-blend-mode: overlay;
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
    }}
    
    @keyframes gradientShift {{
        0% {{ background-position: 0% 50%; }}
        50% {{ background-position: 100% 50%; }}
        100% {{ background-position: 0% 50%; }}
    }}
    
    /* Particle Animation Background */
    .particles {{
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: -1;
    }}
    
    .particle {{
        position: absolute;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 50%;
        animation: float 6s ease-in-out infinite;
    }}
    
    .particle:nth-child(1) {{ width: 4px; height: 4px; left: 10%; animation-delay: 0s; }}
    .particle:nth-child(2) {{ width: 6px; height: 6px; left: 20%; animation-delay: 1s; }}
    .particle:nth-child(3) {{ width: 3px; height: 3px; left: 30%; animation-delay: 2s; }}
    .particle:nth-child(4) {{ width: 5px; height: 5px; left: 40%; animation-delay: 3s; }}
    .particle:nth-child(5) {{ width: 4px; height: 4px; left: 50%; animation-delay: 4s; }}
    .particle:nth-child(6) {{ width: 7px; height: 7px; left: 60%; animation-delay: 5s; }}
    .particle:nth-child(7) {{ width: 3px; height: 3px; left: 70%; animation-delay: 6s; }}
    .particle:nth-child(8) {{ width: 5px; height: 5px; left: 80%; animation-delay: 7s; }}
    .particle:nth-child(9) {{ width: 4px; height: 4px; left: 90%; animation-delay: 8s; }}
    
    @keyframes float {{
        0%, 100% {{ transform: translateY(100vh) rotate(0deg); opacity: 0; }}
        10% {{ opacity: 1; }}
        90% {{ opacity: 1; }}
        100% {{ transform: translateY(-100px) rotate(360deg); opacity: 0; }}
    }}
    
    /* Hero Section */
    .hero-container {{
        text-align: center;
        padding: 4rem 2rem;
        margin: 2rem auto;
        max-width: 1200px;
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 30px;
        box-shadow: 0 25px 50px rgba(0, 0, 0, 0.2);
        animation: heroFadeIn 1.5s ease-out;
        position: relative;
        overflow: hidden;
    }}
    
    .hero-container::before {{
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(255,255,255,0.1), transparent);
        animation: shimmer 3s linear infinite;
        pointer-events: none;
    }}
    
    @keyframes shimmer {{
        0% {{ transform: translateX(-100%) translateY(-100%) rotate(45deg); }}
        100% {{ transform: translateX(100%) translateY(100%) rotate(45deg); }}
    }}
    
    @keyframes heroFadeIn {{
        from {{
            opacity: 0;
            transform: translateY(50px) scale(0.9);
        }}
        to {{
            opacity: 1;
            transform: translateY(0) scale(1);
        }}
    }}
    
    .hero-title {{
        font-size: 4.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #fff 0%, #f0f8ff 50%, #e6f3ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 1rem;
        text-shadow: 0 4px 8px rgba(0,0,0,0.3);
        animation: titlePulse 2s ease-in-out infinite alternate;
        line-height: 1.1;
    }}
    
    @keyframes titlePulse {{
        from {{ text-shadow: 0 4px 8px rgba(0,0,0,0.3), 0 0 20px rgba(255,255,255,0.1); }}
        to {{ text-shadow: 0 4px 8px rgba(0,0,0,0.3), 0 0 30px rgba(255,255,255,0.3); }}
    }}
    
    .hero-subtitle {{
        font-size: 1.4rem;
        color: rgba(255, 255, 255, 0.9);
        margin-bottom: 2rem;
        font-weight: 400;
        line-height: 1.6;
        animation: subtitleSlide 1s ease-out 0.5s both;
    }}
    
    @keyframes subtitleSlide {{
        from {{
            opacity: 0;
            transform: translateY(30px);
        }}
        to {{
            opacity: 1;
            transform: translateY(0);
        }}
    }}
    
    /* Building Cards */
    .building-cards {{
        display: flex;
        gap: 2rem;
        justify-content: center;
        flex-wrap: wrap;
        margin: 3rem 0;
        animation: cardsSlideUp 1s ease-out 1s both;
    }}
    
    /* Ensure cards work in columns */
    div[data-testid="column"] .building-card {{
        width: 100% !important;
        max-width: 350px;
        margin: 0 auto;
    }}
    
    @keyframes cardsSlideUp {{
        from {{
            opacity: 0;
            transform: translateY(60px);
        }}
        to {{
            opacity: 1;
            transform: translateY(0);
        }}
    }}
    
    .building-card {{
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 25px;
        padding: 2.5rem 2rem 1.5rem 2rem;
        width: 320px;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        overflow: hidden;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
    }}
    
    .building-card::before {{
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        transition: left 0.5s;
    }}
    
    .building-card:hover::before {{
        left: 100%;
    }}
    
    .building-card:hover {{
        transform: translateY(-15px) scale(1.05);
        box-shadow: 0 25px 50px rgba(0, 0, 0, 0.2);
        border-color: rgba(255, 255, 255, 0.4);
        background: rgba(255, 255, 255, 0.2);
    }}
    
    .building-icon {{
        font-size: 4rem;
        margin-bottom: 1.5rem;
        display: block;
        animation: iconBounce 2s ease-in-out infinite;
        filter: drop-shadow(0 4px 8px rgba(0,0,0,0.2));
    }}
    
    @keyframes iconBounce {{
        0%, 20%, 50%, 80%, 100% {{ transform: translateY(0); }}
        40% {{ transform: translateY(-10px); }}
        60% {{ transform: translateY(-5px); }}
    }}
    
    .building-title {{
        font-size: 1.8rem;
        font-weight: 700;
        color: white;
        margin-bottom: 1rem;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }}
    
    .building-description {{
        font-size: 1rem;
        color: rgba(255, 255, 255, 0.8);
        line-height: 1.5;
        margin-bottom: 1.5rem;
    }}
    
    .building-features {{
        list-style: none;
        padding: 0;
        margin: 0;
    }}
    
    .building-feature {{
        font-size: 0.9rem;
        color: rgba(255, 255, 255, 0.7);
        margin: 0.5rem 0;
        padding: 0.3rem 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }}
    
    /* Stats Section */
    .stats-container {{
        display: flex;
        justify-content: center;
        gap: 3rem;
        margin: 4rem 0;
        flex-wrap: wrap;
        animation: statsFadeIn 1s ease-out 1.5s both;
    }}
    
    @keyframes statsFadeIn {{
        from {{
            opacity: 0;
            transform: translateY(40px);
        }}
        to {{
            opacity: 1;
            transform: translateY(0);
        }}
    }}
    
    .stat-item {{
        text-align: center;
        background: rgba(255, 255, 255, 0.9);
        border: 1px solid rgba(255, 255, 255, 0.3);
        border-radius: 20px;
        padding: 2rem 1.5rem;
        min-width: 150px;
        transition: all 0.3s ease;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
    }}
    
    .stat-item:hover {{
        transform: translateY(-5px);
        background: rgba(255, 255, 255, 1);
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.2);
    }}
    
    .stat-number {{
        font-size: 2.5rem;
        font-weight: 800;
        color: #667eea;
        display: block;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    
    .stat-label {{
        font-size: 1rem;
        color: rgba(0, 0, 0, 0.7);
        margin-top: 0.5rem;
        font-weight: 500;
    }}
    
    /* Style Streamlit buttons */
    div[data-testid="column"] .stButton > button {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 15px;
        padding: 12px 24px;
        font-weight: 600;
        font-size: 1rem;
        margin-top: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }}
    
    div[data-testid="column"] .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }}
    
    /* Show description text */
    .hero-description {{
        display: block !important;
        visibility: visible !important;
    }}
    
    /* Ensure building cards are properly displayed */
    .building-cards .building-card {{
        display: block !important;
        visibility: visible !important;
    }}
    
    /* Top navigation buttons container */
    .nav-buttons {{
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 9999;
        pointer-events: auto;
        display: flex;
        flex-direction: column;
        gap: 10px;
    }}
    
    .nav-buttons .stButton > button {{
        background: rgba(255, 255, 255, 0.2) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
        border-radius: 25px !important;
        padding: 10px 20px !important;
        color: white !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1) !important;
        font-size: 0.85rem !important;
        width: auto !important;
        margin: 0 !important;
        white-space: nowrap !important;
        pointer-events: auto !important;
        cursor: pointer !important;
    }}
    
    .nav-buttons .stButton > button:hover {{
        background: rgba(255, 255, 255, 0.3) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2) !important;
    }}
    
    /* Responsive Design */
    @media (max-width: 768px) {{
        .hero-title {{
            font-size: 3rem;
        }}
        
        .building-card {{
            width: 280px;
            padding: 2rem 1.5rem;
        }}
        
        .stats-container {{
            gap: 1.5rem;
        }}
        
        .top-buttons {{
            flex-direction: column;
            gap: 5px;
        }}
        
        .top-button {{
            font-size: 0.8rem !important;
            padding: 8px 16px !important;
        }}
    }}
    
    /* Loading Animation */
    .loading-overlay {{
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 8888;
        animation: fadeOut 1s ease-out 2s both;
    }}
    
    @keyframes fadeOut {{
        to {{
            opacity: 0;
            visibility: hidden;
        }}
    }}
    
    .loader {{
        width: 60px;
        height: 60px;
        border: 4px solid rgba(255,255,255,0.3);
        border-top: 4px solid white;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }}
    
    @keyframes spin {{
        0% {{ transform: rotate(0deg); }}
        100% {{ transform: rotate(360deg); }}
    }}
</style>

<!-- Particle Background -->
<div class="particles">
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
</div>

<!-- Loading Screen -->
{f'<div class="loading-overlay"><div class="loader"></div></div>' if not st.session_state.page_loaded else ''}

""", unsafe_allow_html=True)

# Mark page as loaded first
if not st.session_state.page_loaded:
    st.session_state.page_loaded = True

# Top navigation buttons
st.markdown('<div class="nav-buttons">', unsafe_allow_html=True)

if st.button("ℹ️ Info", key="info_button"):
    st.switch_page("pages/info.py")

if st.button("⚙️ How It Works", key="how_button"):
    st.switch_page("pages/how_it_works.py")

if st.button("📊 Optimization Dashboard", key="optimization_button"):
    st.switch_page("pages/optimization dashboard.py")

if st.button("🚪 Logout", key="logout_button"):
    st.session_state.authenticated = False
    st.session_state.username = ""
    st.switch_page("auth.py")

st.markdown('</div>', unsafe_allow_html=True)

# Welcome message
if 'username' in st.session_state and st.session_state.username:
    st.markdown(f'<h1 style="font-family: \'Poppins\', \'Inter\', sans-serif; background: linear-gradient(135deg, #FF6B9D 0%, #C44569 50%, #F8B500 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; text-align: center; font-size: 3.8rem; font-weight: 900; margin: -8rem 0 0.5rem 0; text-shadow: 0 6px 20px rgba(255,107,157,0.5); letter-spacing: -0.03em; position: relative; top: -5rem;">Welcome, <strong>{st.session_state.username}</strong>! 🚀</h1>', unsafe_allow_html=True)

# Hero Section
st.markdown("""
<div class="hero-container">
    <h1 class="hero-title">🤖 KABEO</h1>
    <p class="hero-description" style="font-size: 1.1rem; color: rgba(255,255,255,0.7); margin-bottom: 1.5rem; font-weight: 300;">
        Advanced machine learning algorithms for intelligent energy management and optimization
    </p>
    <p class="hero-subtitle">
        Harness the power of artificial intelligence to optimize energy consumption, 
        predict usage patterns, and create sustainable building solutions for the future.
    </p>
</div>
""", unsafe_allow_html=True)

# Building Type Selection Cards
col1, col2, col3 = st.columns(3, gap="large")

with col1:
    st.markdown("""
    <div class="building-card">
        <span class="building-icon">🏠</span>
        <h3 class="building-title">Residential</h3>
        <p class="building-description">
            Smart home energy optimization for apartments, houses, and residential complexes.
        </p>
        <ul class="building-features">
            <li class="building-feature">🌡️ Climate Control Optimization</li>
            <li class="building-feature">💡 Smart Lighting Systems</li>
            <li class="building-feature">🔋 Solar & Battery Integration</li>
            <li class="building-feature">📱 IoT Device Management</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Select Residential", key="residential", use_container_width=True):
        st.session_state.building_type = "residential"
        st.switch_page("pages/forward_inverse_selector.py")

with col2:
    st.markdown("""
    <div class="building-card">
        <span class="building-icon">🏢</span>
        <h3 class="building-title">Commercial</h3>
        <p class="building-description">
            Enterprise-grade energy management for offices, retail, and commercial spaces.
        </p>
        <ul class="building-features">
            <li class="building-feature">🏢 Multi-Zone Management</li>
            <li class="building-feature">📊 Demand Response Programs</li>
            <li class="building-feature">⚡ Peak Load Optimization</li>
            <li class="building-feature">🌿 Sustainability Reporting</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Select Commercial", key="commercial", use_container_width=True):
        st.session_state.building_type = "commercial"
        st.switch_page("pages/forward_inverse_selector.py")

with col3:
    st.markdown("""
    <div class="building-card">
        <span class="building-icon">🏭</span>
        <h3 class="building-title">Industrial</h3>
        <p class="building-description">
            Heavy-duty energy solutions for manufacturing, processing, and industrial facilities.
        </p>
        <ul class="building-features">
            <li class="building-feature">⚙️ Process Optimization</li>
            <li class="building-feature">🔄 Waste Heat Recovery</li>
            <li class="building-feature">📈 Production Scheduling</li>
            <li class="building-feature">🛠️ Predictive Maintenance</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Select Industrial", key="industrial", use_container_width=True):
        st.session_state.building_type = "industrial"
        st.switch_page("pages/forward_inverse_selector.py")

# Stats Section
st.markdown("""
<div class="stats-container">
    <div class="stat-item">
        <span class="stat-number">95%</span>
        <span class="stat-label">Accuracy Rate</span>
    </div>
    <div class="stat-item">
        <span class="stat-number">5-10%</span>
        <span class="stat-label">Energy Savings</span>
    </div>
    <div class="stat-item">
        <span class="stat-number">24/7</span>
        <span class="stat-label">AI Monitoring</span>
    </div>
    <div class="stat-item">
        <span class="stat-number">10000+</span>
        <span class="stat-label">Buildings Optimized</span>
    </div>
</div>
""", unsafe_allow_html=True)



# JavaScript for enhanced animations
st.markdown("""
<script>
    // Enhanced card interactions
    document.addEventListener('DOMContentLoaded', function() {
        const cards = document.querySelectorAll('.building-card');
        
        cards.forEach(card => {
            card.addEventListener('mouseenter', function() {
                this.style.transform = 'translateY(-15px) scale(1.05)';
            });
            
            card.addEventListener('mouseleave', function() {
                this.style.transform = 'translateY(0) scale(1)';
            });
        });
        
        // Parallax effect for particles
        document.addEventListener('mousemove', function(e) {
            const particles = document.querySelectorAll('.particle');
            const x = e.clientX / window.innerWidth;
            const y = e.clientY / window.innerHeight;
            
            particles.forEach((particle, index) => {
                const speed = (index + 1) * 0.5;
                particle.style.transform += ` translate(${x * speed}px, ${y * speed}px)`;
            });
        });
    });
</script>
""", unsafe_allow_html=True)

# Page loading is handled above