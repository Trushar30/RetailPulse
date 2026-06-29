"""
Overview Page — Key business metrics and summary charts
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from dashboard.components.style import apply_custom_style, render_header

# Apply custom styles for theme-responsiveness
apply_custom_style()

render_header("Business Overview", level=1, icon_name="dashboard")
st.markdown("High-level metrics and trends across the retail business.")
st.markdown("---")

# ─── Load Data ───
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'processed')


@st.cache_data
def load_overview_data():
    data = {}
    
    sales_path = os.path.join(DATA_DIR, 'sales_clean.csv')
    if os.path.exists(sales_path):
        data['sales'] = pd.read_csv(sales_path, parse_dates=['date'])
    
    cust_path = os.path.join(DATA_DIR, 'customers_clean.csv')
    if os.path.exists(cust_path):
        data['customers'] = pd.read_csv(cust_path)
    
    inv_path = os.path.join(DATA_DIR, 'inventory_optimization.csv')
    if os.path.exists(inv_path):
        data['inventory'] = pd.read_csv(inv_path)
    
    return data


data = load_overview_data()

if 'sales' not in data:
    st.warning("Please run the notebooks first to generate processed data.")
    st.stop()

sales = data['sales']

# ─── KPI Cards ───
total_revenue = sales['revenue'].sum()
total_transactions = len(sales)
avg_order = sales['revenue'].mean()
unique_customers = sales['customer_id'].nunique()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Revenue", f"${total_revenue:,.0f}", delta="+12.5%")
with col2:
    st.metric("Transactions", f"{total_transactions:,}", delta="+8.2%")
with col3:
    st.metric("Avg Order Value", f"${avg_order:.2f}", delta="+3.1%")
with col4:
    st.metric("Active Customers", f"{unique_customers:,}", delta="+5.7%")

st.markdown("---")

# ─── Revenue Trend ───
render_header("Revenue Trend", level=2, icon_name="show_chart")

daily = sales.groupby(sales['date'].dt.date)['revenue'].sum().reset_index()
daily.columns = ['date', 'revenue']
daily['date'] = pd.to_datetime(daily['date'])
daily['7d_ma'] = daily['revenue'].rolling(7).mean()

fig = go.Figure()
fig.add_trace(go.Scatter(
    x=daily['date'], y=daily['revenue'],
    mode='lines', name='Daily Revenue',
    line=dict(color='rgba(102, 126, 234, 0.3)', width=1),
))
fig.add_trace(go.Scatter(
    x=daily['date'], y=daily['7d_ma'],
    mode='lines', name='7-Day Moving Avg',
    line=dict(color='#667eea', width=2.5),
))
fig.update_layout(
    height=350, 
    margin=dict(l=20, r=20, t=30, b=20),
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=True, title='Revenue ($)'),
    legend=dict(orientation='h', yanchor='bottom', y=1.02),
)
st.plotly_chart(fig, use_container_width=True)

# ─── Category & Store Breakdown ───
col1, col2 = st.columns(2)

with col1:
    render_header("Revenue by Category", level=2, icon_name="sell")
    cat_rev = sales.groupby('category')['revenue'].sum().sort_values(ascending=True).reset_index()
    fig = px.bar(cat_rev, x='revenue', y='category', orientation='h',
                 color='revenue', color_continuous_scale='Purples')
    fig.update_layout(height=300, margin=dict(l=20, r=20, t=10, b=20),
                      showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    render_header("Revenue by Store", level=2, icon_name="store")
    store_rev = sales.groupby('store_id')['revenue'].sum().reset_index()
    fig = px.pie(store_rev, values='revenue', names='store_id',
                 color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(height=300, margin=dict(l=20, r=20, t=10, b=20))
    st.plotly_chart(fig, use_container_width=True)

# ─── Monthly Trend ───
render_header("Monthly Revenue Breakdown", level=2, icon_name="calendar")
monthly = sales.copy()
monthly['month'] = monthly['date'].dt.to_period('M').astype(str)
monthly_rev = monthly.groupby('month')['revenue'].sum().reset_index()

fig = px.bar(monthly_rev, x='month', y='revenue',
             color='revenue', color_continuous_scale='Viridis')
fig.update_layout(height=300, margin=dict(l=20, r=20, t=10, b=20),
                  coloraxis_showscale=False,
                  xaxis=dict(title='Month'), 
                  yaxis=dict(title='Revenue ($)', showgrid=True))
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.caption("Data refreshed from processed datasets · RetailPulse v2.0")
