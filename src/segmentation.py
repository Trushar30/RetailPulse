"""
segmentation.py - Customer segmentation using clustering algorithms.

Tried both K-Means and DBSCAN. K-Means gave cleaner results for our
use case since the RFM features create naturally spherical clusters.
DBSCAN is included for comparison though.
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt


def find_optimal_k(data, k_range=range(2, 11)):
    """
    Uses elbow method + silhouette score to find optimal number of clusters.
    
    Returns both inertia values and silhouette scores so we can 
    visualize them side by side in the notebook.
    """
    scaler = StandardScaler()
    scaled = scaler.fit_transform(data)
    
    results = {
        'k': [],
        'inertia': [],
        'silhouette': [],
    }
    
    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10, max_iter=300)
        labels = kmeans.fit_predict(scaled)
        
        results['k'].append(k)
        results['inertia'].append(kmeans.inertia_)
        results['silhouette'].append(silhouette_score(scaled, labels))
    
    return pd.DataFrame(results)


def run_kmeans(data, n_clusters=5, features=None):
    """
    Runs K-Means clustering on the given data.
    
    Parameters:
        data: DataFrame with customer features
        n_clusters: Number of clusters (use find_optimal_k to determine this)
        features: List of column names to use. If None, uses all numeric columns.
    
    Returns:
        Tuple of (labels array, fitted KMeans model, fitted scaler)
    """
    if features is None:
        features = data.select_dtypes(include=[np.number]).columns.tolist()
    
    X = data[features].copy()
    
    # standardize — K-Means is distance-based so scale matters
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    model = KMeans(
        n_clusters=n_clusters,
        random_state=42,
        n_init=10,
        max_iter=300,
    )
    labels = model.fit_predict(X_scaled)
    
    # print cluster quality
    sil = silhouette_score(X_scaled, labels)
    print(f"  K-Means (k={n_clusters})")
    print(f"  Silhouette Score: {sil:.3f}")
    print(f"  Inertia: {model.inertia_:.1f}")
    
    return labels, model, scaler


def run_dbscan(data, eps=0.8, min_samples=10, features=None):
    """
    Runs DBSCAN clustering — useful for finding non-spherical clusters
    and automatically detecting outliers.
    
    The eps and min_samples need tuning. I found eps=0.8 works okay
    for our RFM data after standardization.
    """
    if features is None:
        features = data.select_dtypes(include=[np.number]).columns.tolist()
    
    X = data[features].copy()
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    model = DBSCAN(eps=eps, min_samples=min_samples)
    labels = model.fit_predict(X_scaled)
    
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    n_noise = list(labels).count(-1)
    
    print(f"  DBSCAN (eps={eps}, min_samples={min_samples})")
    print(f"  Clusters found: {n_clusters}")
    print(f"  Noise points: {n_noise}")
    
    if n_clusters > 1:
        # silhouette only works if we have 2+ clusters and ignore noise
        mask = labels != -1
        if mask.sum() > 0 and len(set(labels[mask])) > 1:
            sil = silhouette_score(X_scaled[mask], labels[mask])
            print(f"  Silhouette Score (excl. noise): {sil:.3f}")
    
    return labels, model, scaler


def profile_clusters(data, labels, features=None):
    """
    Creates a summary profile for each cluster.
    
    This is the part stakeholders actually care about — 
    what does each cluster look like in business terms?
    """
    df = data.copy()
    df['cluster'] = labels
    
    if features is None:
        features = data.select_dtypes(include=[np.number]).columns.tolist()
    
    # compute mean for each cluster
    profile = df.groupby('cluster')[features].agg(['mean', 'median', 'count']).round(2)
    
    # simpler summary
    summary = df.groupby('cluster')[features].mean().round(2)
    summary['size'] = df.groupby('cluster').size()
    summary['pct'] = (summary['size'] / len(df) * 100).round(1)
    
    return summary


def assign_cluster_names(profile_df, feature_cols):
    """
    Assigns human-readable names to clusters based on their characteristics.
    
    This is a heuristic approach — I look at the relative values of
    key features to decide what to call each cluster.
    """
    names = {}
    
    for cluster in profile_df.index:
        row = profile_df.loc[cluster]
        
        # use RFM-style logic if those features exist
        if 'recency' in feature_cols and 'monetary' in feature_cols:
            r_pct = row.get('recency', 50)
            m_pct = row.get('monetary', 50)
            f_pct = row.get('frequency', 50)
            
            r_median = profile_df['recency'].median() if 'recency' in profile_df.columns else 50
            m_median = profile_df['monetary'].median() if 'monetary' in profile_df.columns else 50
            
            if r_pct < r_median and m_pct > m_median:
                names[cluster] = 'High-Value Active'
            elif r_pct < r_median and m_pct <= m_median:
                names[cluster] = 'Regular Active'
            elif r_pct >= r_median and m_pct > m_median:
                names[cluster] = 'At-Risk High-Value'
            elif r_pct > r_median * 1.5:
                names[cluster] = 'Dormant'
            else:
                names[cluster] = 'Occasional'
        else:
            names[cluster] = f'Segment {cluster}'
    
    return names
