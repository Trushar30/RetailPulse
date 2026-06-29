"""
Churn Analysis Page — Customer churn predictions and risk levels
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

render_header("Churn Analysis", level=1, icon_name="person_cancel")
st.markdown("Identify at-risk customers before they leave using XGBoost predictions.")
st.markdown("---")

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'processed')


@st.cache_data
def load_churn_data():
    data = {}
    
    churn_path = os.path.join(DATA_DIR, 'churn_predictions.csv')
    if os.path.exists(churn_path):
        data['churn'] = pd.read_csv(churn_path)
    
    imp_path = os.path.join(DATA_DIR, 'feature_importance.csv')
    if os.path.exists(imp_path):
        data['importance'] = pd.read_csv(imp_path)
    
    return data


data = load_churn_data()

if 'churn' not in data:
    st.warning("Please run Notebook 04 (Churn Prediction) first.")
    st.stop()

churn = data['churn']

# ─── KPIs ───
total = len(churn)
churned = churn['churned'].sum()
churn_rate = churned / total

high_risk = (churn['churn_risk'] == 'High').sum() if 'churn_risk' in churn.columns else 0

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Customers", f"{total:,}")
with col2:
    st.metric("Churn Rate", f"{churn_rate:.1%}", delta=f"{churned} churned")
with col3:
    st.metric("High Risk", f"{high_risk:,}", delta="Needs attention")
with col4:
    active = total - churned
    st.metric("Active Customers", f"{active:,}")

st.markdown("---")

# ─── Churn Risk Distribution ───
col1, col2 = st.columns(2)

with col1:
    render_header("Risk Level Distribution", level=2, icon_name="donut_large")
    if 'churn_risk' in churn.columns:
        risk_counts = churn['churn_risk'].value_counts()
        colors = {'Low': '#2ecc71', 'Medium': '#f39c12', 'High': '#e74c3c'}
        
        fig = px.pie(
            values=risk_counts.values,
            names=risk_counts.index,
            color=risk_counts.index,
            color_discrete_map=colors,
            hole=0.45,
        )
        fig.update_layout(height=320, margin=dict(l=20, r=20, t=10, b=20))
        st.plotly_chart(fig, use_container_width=True)

with col2:
    render_header("Churn Probability Distribution", level=2, icon_name="show_chart")
    if 'churn_probability' in churn.columns:
        fig = px.histogram(
            churn, x='churn_probability', nbins=40,
            color_discrete_sequence=['#667eea'],
            labels={'churn_probability': 'Churn Probability'},
        )
        fig.add_vline(x=0.5, line_dash='dash', line_color='red',
                      annotation_text='Threshold (0.5)')
        fig.update_layout(height=320, margin=dict(l=20, r=20, t=10, b=20),
                          showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

# ─── Feature Importance ───
st.markdown("---")
render_header("Feature Importance (Churn Drivers)", level=2, icon_name="analytics")

if 'importance' in data:
    imp = data['importance'].sort_values('importance', ascending=True).tail(10)
    
    fig = px.bar(imp, x='importance', y='feature', orientation='h',
                 color='importance', color_continuous_scale='Reds')
    fig.update_layout(
        height=350, margin=dict(l=20, r=20, t=10, b=20),
        coloraxis_showscale=False,
        xaxis=dict(title='Importance Score'),
        yaxis=dict(title=''),
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Feature importance data not available. Run Notebook 04.")

# ─── Risk by Segment ───
st.markdown("---")
render_header("Churn Distribution by Region", level=2, icon_name="map")

if 'region' in churn.columns:
    region_churn = churn.groupby('region').agg(
        total=('customer_id', 'count'),
        churned=('churned', 'sum'),
    ).reset_index()
    region_churn['churn_rate'] = (region_churn['churned'] / region_churn['total'] * 100).round(1)
    
    fig = px.bar(region_churn, x='region', y='churn_rate',
                 color='churn_rate', color_continuous_scale='RdYlGn_r',
                 text='churn_rate', labels={'churn_rate': 'Churn Rate (%)'})
    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig.update_layout(
        height=300, margin=dict(l=20, r=20, t=10, b=20),
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig, use_container_width=True)

# ─── High Risk Customer List ───
st.markdown("---")
render_header("High-Risk Customers List", level=2, icon_name="warning")

if 'churn_risk' in churn.columns:
    risk_filter = st.selectbox("Filter by Risk Level", ['All', 'High', 'Medium', 'Low'])
    
    if risk_filter == 'All':
        filtered = churn
    else:
        filtered = churn[churn['churn_risk'] == risk_filter]
    
    display_cols = ['customer_id', 'age', 'gender', 'region', 'recency', 
                    'frequency', 'monetary', 'churn_probability', 'churn_risk']
    available_cols = [c for c in display_cols if c in filtered.columns]
    
    st.dataframe(
        filtered[available_cols].sort_values('churn_probability', ascending=False).head(50),
        use_container_width=True,
        hide_index=True,
    )

# ─── Export ───
st.markdown("---")
csv = churn.to_csv(index=False)
st.download_button(
    label="Download Churn Predictions",
    data=csv,
    file_name="churn_predictions.csv",
    mime="text/csv",
    icon=":material/download:",
)

st.caption("XGBoost + SHAP Explainability · RetailPulse v2.0")
