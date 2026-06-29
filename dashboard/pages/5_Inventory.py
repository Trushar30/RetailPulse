"""
Inventory Page — Stock levels, optimization recommendations, and alerts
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

render_header("Inventory Optimization", level=1, icon_name="inventory")
st.markdown("Smart reorder recommendations based on demand forecasting and safety stock analysis.")
st.markdown("---")

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'processed')


@st.cache_data
def load_inventory_data():
    data = {}
    
    opt_path = os.path.join(DATA_DIR, 'inventory_optimization.csv')
    if os.path.exists(opt_path):
        data['optimization'] = pd.read_csv(opt_path)
    
    kpi_path = os.path.join(DATA_DIR, 'inventory_kpis.csv')
    if os.path.exists(kpi_path):
        data['kpis'] = pd.read_csv(kpi_path)
    
    return data


data = load_inventory_data()

if 'optimization' not in data:
    st.warning("Please run Notebook 05 (Inventory Optimization) first.")
    st.stop()

opt = data['optimization']

# ─── KPIs ───
total = len(opt)
reorder_now = (opt['action'] == 'REORDER NOW').sum()
overstocked = (opt['action'] == 'OVERSTOCKED').sum()
avg_supply = opt['days_of_supply'].mean()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total SKUs", f"{total:,}")
with col2:
    st.metric("Need Reorder", f"{reorder_now}", delta="Urgent" if reorder_now > 0 else "All good")
with col3:
    st.metric("Overstocked", f"{overstocked}", delta="Review needed")
with col4:
    st.metric("Avg Days of Supply", f"{avg_supply:.0f} days")

st.markdown("---")

# ─── Action Summary ───
col1, col2 = st.columns(2)

with col1:
    render_header("Inventory Actions", level=2, icon_name="assessment")
    action_counts = opt['action'].value_counts()
    colors_map = {
        'REORDER NOW': '#e74c3c',
        'REORDER SOON': '#f39c12',
        'ADEQUATE': '#2ecc71',
        'OVERSTOCKED': '#3498db',
    }
    
    fig = px.pie(
        values=action_counts.values,
        names=action_counts.index,
        color=action_counts.index,
        color_discrete_map=colors_map,
        hole=0.4,
    )
    fig.update_layout(height=320, margin=dict(l=20, r=20, t=10, b=20))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    render_header("Days of Supply by Category", level=2, icon_name="category")
    cat_supply = opt.groupby('category')['days_of_supply'].mean().sort_values(ascending=True).reset_index()
    
    fig = px.bar(cat_supply, x='days_of_supply', y='category', orientation='h',
                 color='days_of_supply', color_continuous_scale='RdYlGn')
    fig.add_vline(x=14, line_dash='dash', line_color='red',
                  annotation_text='2-week min')
    fig.update_layout(
        height=320, margin=dict(l=20, r=20, t=10, b=20),
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig, use_container_width=True)

# ─── Urgency by Category ───
st.markdown("---")
render_header("Category Health Overview", level=2, icon_name="health_and_safety")

cat_action = pd.crosstab(opt['category'], opt['action'])
cat_pct = cat_action.div(cat_action.sum(axis=1), axis=0) * 100

fig = px.bar(
    cat_pct.reset_index().melt(id_vars='category', var_name='Action', value_name='Percentage'),
    x='category', y='Percentage', color='Action',
    color_discrete_map=colors_map,
    barmode='stack',
)
fig.update_layout(
    height=350, margin=dict(l=20, r=20, t=10, b=20),
    xaxis=dict(title='Category'),
    yaxis=dict(title='Percentage (%)', showgrid=True),
    legend=dict(orientation='h', yanchor='bottom', y=1.02),
)
st.plotly_chart(fig, use_container_width=True)

# ─── Detailed Table ───
st.markdown("---")
render_header("Inventory Details", level=2, icon_name="info")

# filters
col1, col2, col3 = st.columns(3)

with col1:
    cat_filter = st.selectbox("Category", ['All'] + sorted(opt['category'].unique().tolist()))
with col2:
    action_filter = st.selectbox("Action", ['All'] + sorted(opt['action'].unique().tolist()))
with col3:
    store_filter = st.selectbox("Store", ['All'] + sorted(opt['store_id'].unique().tolist()))

filtered = opt.copy()
if cat_filter != 'All':
    filtered = filtered[filtered['category'] == cat_filter]
if action_filter != 'All':
    filtered = filtered[filtered['action'] == action_filter]
if store_filter != 'All':
    filtered = filtered[filtered['store_id'] == store_filter]

display_cols = ['product_id', 'store_id', 'category', 'current_stock', 
                'daily_demand_avg', 'safety_stock', 'reorder_point', 
                'eoq', 'days_of_supply', 'recommended_order_qty', 'action', 'urgency']

st.dataframe(
    filtered[display_cols].sort_values('days_of_supply'),
    use_container_width=True,
    hide_index=True,
    height=400,
)

st.caption(f"Showing {len(filtered)} of {len(opt)} items")

# ─── Export ───
st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    csv_all = opt.to_csv(index=False)
    st.download_button(
        label="Download All Inventory Data",
        data=csv_all,
        file_name="inventory_optimization.csv",
        mime="text/csv",
        icon=":material/download:",
    )

with col2:
    reorder_items = opt[opt['action'].isin(['REORDER NOW', 'REORDER SOON'])]
    csv_reorder = reorder_items.to_csv(index=False)
    st.download_button(
        label="Download Reorder List Only",
        data=csv_reorder,
        file_name="reorder_list.csv",
        mime="text/csv",
        icon=":material/download:",
    )

st.caption("Safety Stock + EOQ Optimization · RetailPulse v2.0")
