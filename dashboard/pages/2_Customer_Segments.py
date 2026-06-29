"""
Customer Segments Page — Visualize segmentation results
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

render_header("Customer Segments", level=1, icon_name="group")
st.markdown("RFM-based customer segmentation using K-Means clustering.")
st.markdown("---")

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'processed')


@st.cache_data
def load_segments():
    path = os.path.join(DATA_DIR, 'customer_segments.csv')
    if os.path.exists(path):
        return pd.read_csv(path)
    return None


segments = load_segments()

if segments is None:
    st.warning("Please run Notebook 02 (Customer Segmentation) first.")
    st.stop()

# ─── Segment Overview ───
segment_col = 'segment_name' if 'segment_name' in segments.columns else 'segment'
seg_counts = segments[segment_col].value_counts()

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Customers", f"{len(segments):,}")
with col2:
    st.metric("Segments Found", f"{segments[segment_col].nunique()}")
with col3:
    top_seg = seg_counts.index[0] if len(seg_counts) > 0 else "N/A"
    st.metric("Largest Segment", top_seg)

st.markdown("---")

# ─── Segment Distribution ───
col1, col2 = st.columns(2)

with col1:
    render_header("Segment Distribution", level=2, icon_name="pie_chart")
    fig = px.pie(
        values=seg_counts.values,
        names=seg_counts.index,
        color_discrete_sequence=px.colors.qualitative.Set2,
        hole=0.4,
    )
    fig.update_layout(height=350, margin=dict(l=20, r=20, t=10, b=20))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    render_header("Segment Profiles", level=2, icon_name="badge")
    profile = segments.groupby(segment_col)[['recency', 'frequency', 'monetary']].mean().round(1)
    profile['size'] = segments.groupby(segment_col).size()
    st.dataframe(profile, use_container_width=True, height=350)

# ─── RFM Scatter ───
render_header("RFM Cluster Visualization", level=2, icon_name="ads_click")

x_axis = st.selectbox("X Axis", ['recency', 'frequency', 'monetary'], index=0)
y_axis = st.selectbox("Y Axis", ['recency', 'frequency', 'monetary'], index=2)

fig = px.scatter(
    segments, x=x_axis, y=y_axis, color=segment_col,
    color_discrete_sequence=px.colors.qualitative.Set2,
    opacity=0.6, hover_data=['customer_id', 'rfm_score'],
)
fig.update_layout(
    height=450, 
    margin=dict(l=20, r=20, t=30, b=20),
    xaxis=dict(showgrid=True),
    yaxis=dict(showgrid=True),
)
st.plotly_chart(fig, use_container_width=True)

# ─── Segment Heatmap ───
render_header("Segment Characteristics Heatmap", level=2, icon_name="view_cozy")

heatmap_data = segments.groupby(segment_col)[['recency', 'frequency', 'monetary']].mean()
# normalize for heatmap
heatmap_norm = (heatmap_data - heatmap_data.min()) / (heatmap_data.max() - heatmap_data.min())

fig = px.imshow(
    heatmap_norm.T, 
    text_auto='.2f',
    color_continuous_scale='YlOrRd',
    labels=dict(color='Normalized Value'),
    aspect='auto',
)
fig.update_layout(height=250, margin=dict(l=20, r=20, t=10, b=20))
st.plotly_chart(fig, use_container_width=True)

# ─── Export ───
st.markdown("---")
render_header("Export Data", level=2, icon_name="download")

csv = segments.to_csv(index=False)
st.download_button(
    label="Download Segments CSV",
    data=csv,
    file_name="customer_segments.csv",
    mime="text/csv",
    icon=":material/download:",
)

st.caption("Segmentation via K-Means on RFM features · RetailPulse v2.0")
