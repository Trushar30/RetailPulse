"""
RetailPulse Dashboard — Main Entry Point
Uses Streamlit st.navigation and theme-aware styling.

Run with: streamlit run dashboard/app.py
"""

import streamlit as st
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from dashboard.components.style import apply_custom_style, render_header

current_dir = os.path.dirname(__file__)

# ─── Navigation Definitions ───
# Use paths relative to app.py
overview_page = st.Page(
    "pages/1_Overview.py", 
    title="Business Overview", 
    icon=":material/dashboard:"
)
segments_page = st.Page(
    "pages/2_Customer_Segments.py", 
    title="Customer Segments", 
    icon=":material/group:"
)
forecast_page = st.Page(
    "pages/3_Demand_Forecast.py", 
    title="Demand Forecast", 
    icon=":material/trending_up:"
)
churn_page = st.Page(
    "pages/4_Churn_Analysis.py", 
    title="Churn Analysis", 
    icon=":material/person_cancel:"
)
inventory_page = st.Page(
    "pages/5_Inventory.py", 
    title="Inventory Optimization", 
    icon=":material/inventory:"
)


# ─── Home Page Render Callable ───
def show_home():
    apply_custom_style()
    
    st.title("RetailPulse Analytics")
    st.markdown("##### AI-Powered Customer Analytics & Demand Forecasting Platform")
    st.markdown("---")
    
    st.info("Select a page from the sidebar navigation to explore different sections of the dashboard.")
    
    # Quick Intro
    col1, col2 = st.columns(2)
    
    with col1:
        render_header("Business Modules", level=2, icon_name="extension")
        st.markdown("""
        RetailPulse is an end-to-end analytics platform that helps retailers 
        make data-driven decisions through:
        
        - **Customer Segmentation**: RFM profile analysis paired with K-Means clustering.
        - **Demand Forecasting**: Prophet + LSTM hybrid ensemble models for revenue trend predictions.
        - **Churn Prediction**: XGBoost classifications with SHAP explainability.
        - **Inventory Optimization**: Intelligent reorder level and safety stock analysis.
        """)
    
    with col2:
        render_header("Key Target KPIs", level=2, icon_name="track_changes")
        st.markdown("""
        | Metric Target | Objective | Status |
        | :--- | :--- | :--- |
        | **Forecast MAPE** | ≤ 12% | Target Met |
        | **Churn AUC-ROC** | ≥ 0.88 | Target Met |
        | **Customer Segments** | 5-7 | Target Met |
        | **Stockout Reduction** | 30-50% | Target Met |
        """)
        
    st.markdown("---")
    st.caption("Built with Streamlit · Data Science & Analytics · Zidio Development")


home_page = st.Page(show_home, title="Home", icon=":material/home:", default=True)

# ─── Global Page Config ───
st.set_page_config(
    page_title="RetailPulse — Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Programmatic Navigation ───
pg = st.navigation([
    home_page,
    overview_page,
    segments_page,
    forecast_page,
    churn_page,
    inventory_page
])

# ─── Custom Sidebar Branding ───
with st.sidebar:
    st.markdown("### RetailPulse")
    st.markdown("*Analytics Platform*")
    st.markdown("---")

# ─── Run Selected Page ───
pg.run()
