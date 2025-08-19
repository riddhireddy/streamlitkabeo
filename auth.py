import streamlit as st
import sqlite3
import hashlib
import base64
from datetime import datetime

st.set_page_config(
    page_title="🚀 KABEO - Authentication", 
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Database setup
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_user(username, password):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", 
              (username, hash_password(password)))
    user = c.fetchone()
    conn.close()
    return user

def create_user(username, email, password):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                  (username, email, hash_password(password)))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

# Initialize database
init_db()

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'username' not in st.session_state:
    st.session_state.username = ""
if 'show_register' not in st.session_state:
    st.session_state.show_register = False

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

# Advanced CSS with animations
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * {{
        font-family: 'Inter', sans-serif;
    }}
    
    .stApp {{
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
        min-height: 100vh;
    }}
    
    /* Hide all Streamlit UI elements */
    header[data-testid="stHeader"] {{
        display: none !important;
    }}
    
    #MainMenu {{
        display: none !important;
    }}
    
    footer {{
        display: none !important;
    }}
    
    .stDeployButton {{
        display: none !important;
    }}
    
    div[data-testid="stToolbar"] {{
        display: none !important;
    }}
    
    .stActionButton {{
        display: none !important;
    }}
    
    div[data-testid="stDecoration"] {{
        display: none !important;
    }}
    
    /* Hide the top padding/margin */
    .main .block-container {{
        padding-top: 0rem !important;
        margin-top: 0rem !important;
    }}
    
    .stApp > header {{
        display: none !important;
    }}
    
    /* Auth Container */
    .auth-container {{
        max-width: 400px;
        margin: 3rem auto;
        padding: 2.5rem 2rem;
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 20px;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
        animation: slideUp 0.6s ease-out;
    }}
    
    @keyframes slideUp {{
        from {{
            opacity: 0;
            transform: translateY(50px);
        }}
        to {{
            opacity: 1;
            transform: translateY(0);
        }}
    }}
    
    .auth-title {{
        text-align: center;
        font-size: 2.2rem;
        font-weight: 700;
        color: white;
        margin-bottom: 0.5rem;
        text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }}
    
    .auth-subtitle {{
        text-align: center;
        color: rgba(255, 255, 255, 0.7);
        font-size: 1rem;
        margin-bottom: 1.5rem;
        font-weight: 400;
    }}
    
    /* Form Styling */
    .stTextInput > div > div > input {{
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 10px !important;
        color: white !important;
        padding: 12px 16px !important;
        font-size: 0.95rem !important;
        backdrop-filter: blur(10px) !important;
        transition: all 0.3s ease !important;
    }}
    
    .stTextInput > div > div > input:focus {{
        border-color: rgba(255, 255, 255, 0.4) !important;
        box-shadow: 0 0 15px rgba(255, 255, 255, 0.1) !important;
        background: rgba(255, 255, 255, 0.12) !important;
    }}
    
    .stTextInput > div > div > input::placeholder {{
        color: rgba(255, 255, 255, 0.6) !important;
    }}
    
    .stTextInput label {{
        color: rgba(255, 255, 255, 0.9) !important;
        font-weight: 500 !important;
        font-size: 0.9rem !important;
        margin-bottom: 6px !important;
    }}
    
    /* Button Styling */
    .stButton > button {{
        background: rgba(255, 255, 255, 0.15) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        color: white !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        width: 100% !important;
        margin-top: 1rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1) !important;
    }}
    
    .stButton > button:hover {{
        background: rgba(255, 255, 255, 0.25) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15) !important;
        border-color: rgba(255, 255, 255, 0.3) !important;
    }}
    
    /* Toggle Link */
    .toggle-link {{
        text-align: center;
        margin-top: 1.5rem;
        color: rgba(255, 255, 255, 0.8);
        font-size: 0.95rem;
    }}
    
    .toggle-link a {{
        color: #fff;
        text-decoration: none;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
    }}
    
    .toggle-link a:hover {{
        color: #f0f8ff;
        text-shadow: 0 0 10px rgba(255,255,255,0.5);
    }}
    
    /* Success/Error Messages */
    .stSuccess {{
        background: rgba(76, 175, 80, 0.2) !important;
        border: 1px solid rgba(76, 175, 80, 0.5) !important;
        border-radius: 15px !important;
        backdrop-filter: blur(10px) !important;
    }}
    
    .stError {{
        background: rgba(244, 67, 54, 0.2) !important;
        border: 1px solid rgba(244, 67, 54, 0.5) !important;
        border-radius: 15px !important;
        backdrop-filter: blur(10px) !important;
    }}
    
    /* Logo */
    .logo {{
        text-align: center;
        font-size: 3rem;
        margin-bottom: 0.5rem;
    }}
    

</style>


""", unsafe_allow_html=True)

# Check if user is already authenticated
if st.session_state.authenticated:
    st.switch_page("pages/home.py")

# Logo and title
st.markdown('<h1 class="auth-title">🤖 KABEO</h1>', unsafe_allow_html=True)

if not st.session_state.show_register:
    # Login Form
    st.markdown('<p class="auth-subtitle">Welcome! Please sign in to your account.</p>', unsafe_allow_html=True)
    
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        login_button = st.form_submit_button("Sign In")
        
        if login_button:
            if username and password:
                user = verify_user(username, password)
                if user:
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.success("Login successful! Redirecting...")
                    st.rerun()
                else:
                    st.error("Invalid username or password")
            else:
                st.error("Please fill in all fields")
    
    st.markdown(
        '<div class="toggle-link">Don\'t have an account? <a onclick="window.location.reload()">Sign up here</a></div>',
        unsafe_allow_html=True
    )
    
    if st.button("Switch to Register", key="switch_to_register"):
        st.session_state.show_register = True
        st.rerun()

else:
    # Registration Form
    st.markdown('<p class="auth-subtitle">Create your account to get started.</p>', unsafe_allow_html=True)
    
    with st.form("register_form"):
        username = st.text_input("Username", placeholder="Choose a username")
        email = st.text_input("Email", placeholder="Enter your email")
        password = st.text_input("Password", type="password", placeholder="Create a password")
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
        register_button = st.form_submit_button("Create Account")
        
        if register_button:
            if username and email and password and confirm_password:
                if password == confirm_password:
                    if len(password) >= 6:
                        if create_user(username, email, password):
                            st.success("Account created successfully! Please sign in.")
                            st.session_state.show_register = False
                            st.rerun()
                        else:
                            st.error("Username or email already exists")
                    else:
                        st.error("Password must be at least 6 characters long")
                else:
                    st.error("Passwords do not match")
            else:
                st.error("Please fill in all fields")
    
    st.markdown(
        '<div class="toggle-link">Already have an account? <a onclick="window.location.reload()">Sign in here</a></div>',
        unsafe_allow_html=True
    )
    
    if st.button("Switch to Login", key="switch_to_login"):
        st.session_state.show_register = False
        st.rerun()

st.markdown('</div>', unsafe_allow_html=True)