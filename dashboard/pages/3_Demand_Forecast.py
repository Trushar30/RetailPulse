"""
Demand Forecast Page — Forecasting results and what-if analysis
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from dashboard.components.style import apply_custom_style, render_header

# Apply custom styles for theme-responsiveness
apply_custom_style()

render_header("Demand Forecasting", level=1, icon_name="trending_up")
st.markdown("Prophet + LSTM hybrid ensemble for accurate demand prediction.")
st.markdown("---")

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'processed')


@st.cache_data
def load_forecast_data():
    data = {}
    
    ts_path = os.path.join(DATA_DIR, 'daily_revenue.csv')
    if os.path.exists(ts_path):
        data['timeseries'] = pd.read_csv(ts_path, parse_dates=['ds'])
    
    fc_path = os.path.join(DATA_DIR, 'forecast_results.csv')
    if os.path.exists(fc_path):
        data['forecast'] = pd.read_csv(fc_path, parse_dates=['ds'])
    
    comp_path = os.path.join(DATA_DIR, 'model_comparison.csv')
    if os.path.exists(comp_path):
        data['comparison'] = pd.read_csv(comp_path)
    
    return data


data = load_forecast_data()

if 'timeseries' not in data:
    st.warning("Please run Notebook 03 (Demand Forecasting) first.")
    st.stop()

ts = data['timeseries']

# ─── KPIs ───
if 'comparison' in data:
    comp = data['comparison']
    col1, col2, col3 = st.columns(3)
    
    for i, (col, row_idx) in enumerate(zip([col1, col2, col3], range(min(3, len(comp))))):
        with col:
            model_name = comp.iloc[row_idx]['Model']
            mape = comp.iloc[row_idx]['MAPE (%)']
            st.metric(f"{model_name} MAPE", f"{mape:.1f}%", 
                     delta="Meets target" if mape <= 12 else "Above target")
    
    st.markdown("---")

# ─── Time Series Plot ───
render_header("Historical Revenue & Forecast", level=2, icon_name="show_chart")

fig = go.Figure()

# historical data
fig.add_trace(go.Scatter(
    x=ts['ds'], y=ts['y'],
    mode='lines', name='Historical Revenue',
    line=dict(color='rgba(102, 126, 234, 0.3)', width=1.5),
))

# forecast overlay
if 'forecast' in data:
    fc = data['forecast']
    
    # Use #3b82f6 (blue) instead of #1a1a2e so it is visible in dark mode
    fig.add_trace(go.Scatter(
        x=fc['ds'], y=fc['actual'],
        mode='lines', name='Actual (Test)',
        line=dict(color='#3b82f6', width=2),
    ))
    fig.add_trace(go.Scatter(
        x=fc['ds'], y=fc['hybrid'],
        mode='lines', name='Hybrid Forecast',
        line=dict(color='#e74c3c', width=2, dash='dash'),
    ))
    fig.add_trace(go.Scatter(
        x=fc['ds'], y=fc['prophet'],
        mode='lines', name='Prophet',
        line=dict(color='#2ecc71', width=1.5, dash='dot'),
        visible='legendonly',
    ))
    
    if 'lstm' in fc.columns:
        fig.add_trace(go.Scatter(
            x=fc['ds'], y=fc['lstm'],
            mode='lines', name='LSTM',
            line=dict(color='#f39c12', width=1.5, dash='dot'),
            visible='legendonly',
        ))

fig.update_layout(
    height=400,
    margin=dict(l=20, r=20, t=30, b=20),
    xaxis=dict(showgrid=False, title='Date'),
    yaxis=dict(showgrid=True, title='Revenue ($)'),
    legend=dict(orientation='h', yanchor='bottom', y=1.02),
)
st.plotly_chart(fig, use_container_width=True)

# ─── Model Comparison Table ───
if 'comparison' in data:
    render_header("Model Performance Comparison", level=2, icon_name="table_chart")
    st.dataframe(
        data['comparison'].style.highlight_min(subset=['MAPE (%)'], color='#d4edda'),
        use_container_width=True,
        hide_index=True,
    )

# ─── What-If Analysis ───
st.markdown("---")
render_header("What-If Simulation", level=2, icon_name="tune")
st.markdown("Simulate demand changes by adjusting the growth factor.")

col1, col2 = st.columns([1, 2])

with col1:
    growth = st.slider("Growth Factor", min_value=-30, max_value=50, value=0, step=5, 
                       format="%d%%")
    forecast_days = st.slider("Forecast Horizon (days)", min_value=7, max_value=90, value=30)

with col2:
    # simple projection based on recent trend
    recent = ts.tail(30)['y'].values
    base_forecast = np.tile(recent, (forecast_days // 30) + 1)[:forecast_days]
    adjusted = base_forecast * (1 + growth / 100)
    
    future_dates = pd.date_range(start=ts['ds'].max() + pd.Timedelta(days=1), periods=forecast_days)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=ts.tail(60)['ds'], y=ts.tail(60)['y'],
        mode='lines', name='Recent History',
        line=dict(color='#667eea', width=1.5),
    ))
    fig.add_trace(go.Scatter(
        x=future_dates, y=adjusted,
        mode='lines', name=f'Projected ({growth:+d}%)',
        line=dict(color='#e74c3c', width=2),
        fill='tonexty', fillcolor='rgba(231, 76, 60, 0.1)',
    ))
    
    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=10, b=20),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, title='Revenue ($)'),
    )
    st.plotly_chart(fig, use_container_width=True)

# ─── Export ───
st.markdown("---")
if 'forecast' in data:
    csv = data['forecast'].to_csv(index=False)
    st.download_button(
        label="Download Forecast Results",
        data=csv,
        file_name="forecast_results.csv",
        mime="text/csv",
        icon=":material/download:",
    )

st.caption("Prophet + LSTM Hybrid Ensemble · RetailPulse v2.0")
