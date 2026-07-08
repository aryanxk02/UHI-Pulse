import streamlit as st

st.set_page_config(page_title="UHI-Pulse AI", page_icon="🏙️", layout="wide")

# --- GLOBAL WEBSITE HEADER ---
# This renders at the top of every single page automatically
st.markdown("""
    <div style="background-color:#1E293B; padding:20px; border-radius:10px; margin-bottom:25px; border-left: 8px solid #EF4444;">
        <h1 style="color:white; margin:0; font-size:32px;">🌍 UHI-PULSE SYSTEM</h1>
        <p style="color:#94A3B8; margin:5px 0 0 0; font-size:16px;">
            Open-Source Urban Heat Island Analytics & Predictive Climate Engineering Sandbox
        </p>
    </div>
""", unsafe_allow_html=True)

# Define the individual pages using modern Streamlit routing architecture
page_1 = st.Page("page1_dashboard.py", title="Real-Time Analytics", icon="📊", default=True)
page_2 = st.Page("page2_dashboard.py", title="Predictive AI Models", icon="🤖")

with st.sidebar:
    st.markdown("""
        <div style="background-color: #1E293B; padding: 12px; border-radius: 8px; margin-bottom: 20px; border: 1px solid #334155;">
            <p style="margin: 0; font-size: 12px; color: #E2E8F0; font-weight: 500;">
                🛰️ Global Microclimate Sandbox
            </p>
            <p style="margin: 5px 0 0 0; font-size: 11px; color: #94A3B8; line-height: 1.4;">
                Analyzing the mathematical intersection of structural urban density.
            </p>
        </div>
    """, unsafe_allow_html=True)
# Initialize and execute navigation layout framework
pg = st.navigation([page_1, page_2])
pg.run()
