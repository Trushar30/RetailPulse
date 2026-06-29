"""
feature_engineering.py - Feature engineering for the project.

This is where the raw data gets transformed into useful ML features.
RFM scoring is the big one here — it's the foundation for customer
segmentation and also feeds into the churn model.
"""

import pandas as pd
import numpy as np


def compute_rfm(sales_df, reference_date=None):
    """
    Computes RFM (Recency, Frequency, Monetary) scores for each customer.
    
    RFM is a classic marketing technique — I chose it because:
    - Simple to explain to business stakeholders
    - Proven effective for customer segmentation
    - Easy to compute and interpret
    
    Parameters:
        sales_df: Sales DataFrame with customer_id, date, revenue
        reference_date: Date to compute recency from (defaults to max date in data)
    
    Returns:
        DataFrame with customer_id, recency, frequency, monetary, and RFM scores
    """
    # filter out transactions without customer IDs (walk-ins)
    df = sales_df.dropna(subset=['customer_id']).copy()
    
    if reference_date is None:
        reference_date = df['date'].max() + pd.Timedelta(days=1)
    
    # aggregate per customer
    rfm = df.groupby('customer_id').agg({
        'date': lambda x: (reference_date - x.max()).days,  # recency
        'transaction_id': 'nunique',                          # frequency
        'revenue': 'sum',                                     # monetary
    }).reset_index()
    
    rfm.columns = ['customer_id', 'recency', 'frequency', 'monetary']
    
    # RFM scoring (1-5 scale using quantiles)
    # lower recency is better, so we reverse the scoring
    rfm['R_score'] = pd.qcut(rfm['recency'], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm['F_score'] = pd.qcut(rfm['frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm['M_score'] = pd.qcut(rfm['monetary'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    
    # combined RFM score
    rfm['rfm_score'] = rfm['R_score'] + rfm['F_score'] + rfm['M_score']
    
    # customer segments based on RFM
    rfm['segment'] = rfm.apply(_assign_rfm_segment, axis=1)
    
    return rfm


def _assign_rfm_segment(row):
    """
    Assigns a business-friendly segment name based on RFM scores.
    I based these thresholds on common retail segmentation practices.
    """
    r, f, m = row['R_score'], row['F_score'], row['M_score']
    
    if r >= 4 and f >= 4 and m >= 4:
        return 'Champions'
    elif r >= 3 and f >= 3 and m >= 3:
        return 'Loyal Customers'
    elif r >= 4 and f <= 2:
        return 'New Customers'
    elif r >= 3 and f >= 3 and m <= 2:
        return 'Potential Loyalists'
    elif r <= 2 and f >= 3 and m >= 3:
        return 'At Risk'
    elif r <= 2 and f <= 2 and m >= 3:
        return 'Can\'t Lose Them'
    elif r <= 2 and f <= 2 and m <= 2:
        return 'Lost'
    else:
        return 'Need Attention'


def add_rolling_features(df, column='revenue', windows=[7, 14, 30]):
    """
    Adds rolling average and standard deviation features.
    
    These capture trends and volatility in the time series,
    which helps both forecasting and anomaly detection.
    """
    df = df.copy()
    for w in windows:
        df[f'{column}_rolling_mean_{w}d'] = df[column].rolling(window=w, min_periods=1).mean()
        df[f'{column}_rolling_std_{w}d'] = df[column].rolling(window=w, min_periods=1).std()
    
    return df


def add_time_features(df, date_col='date'):
    """
    Extracts useful time-based features from the date column.
    These are important for capturing seasonality in models.
    """
    df = df.copy()
    df['year'] = df[date_col].dt.year
    df['month'] = df[date_col].dt.month
    df['day_of_week'] = df[date_col].dt.dayofweek
    df['day_of_month'] = df[date_col].dt.day
    df['week_of_year'] = df[date_col].dt.isocalendar().week.astype(int)
    df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
    
    # quarter — useful for business reporting
    df['quarter'] = df[date_col].dt.quarter
    
    # is holiday season (Nov-Dec)
    df['is_holiday_season'] = df['month'].isin([11, 12]).astype(int)
    
    return df


def compute_customer_features(sales_df, customer_df):
    """
    Merges sales-derived features with customer profiles.
    This creates the final feature set used for churn prediction.
    """
    # get RFM first
    rfm = compute_rfm(sales_df)
    
    # purchase patterns per customer
    cust_sales = sales_df.dropna(subset=['customer_id']).copy()
    
    purchase_stats = cust_sales.groupby('customer_id').agg({
        'revenue': ['mean', 'std', 'sum'],
        'quantity': ['mean', 'sum'],
        'category': lambda x: x.nunique(),  # how many categories they buy from
        'store_id': lambda x: x.nunique(),   # how many stores they visit
    })
    purchase_stats.columns = [
        'avg_revenue', 'std_revenue', 'total_revenue',
        'avg_quantity', 'total_quantity',
        'n_categories', 'n_stores'
    ]
    purchase_stats = purchase_stats.reset_index()
    
    # merge everything together
    features = customer_df.merge(rfm, on='customer_id', how='left')
    features = features.merge(purchase_stats, on='customer_id', how='left')
    
    # fill NaNs for customers without purchases
    features['frequency'] = features['frequency'].fillna(0)
    features['monetary'] = features['monetary'].fillna(0)
    features['recency'] = features['recency'].fillna(999)  # high recency = inactive
    
    return features


def prepare_timeseries(sales_df, freq='D', agg_col='revenue'):
    """
    Aggregates sales data into a clean time series for forecasting.
    
    Prophet needs a specific format: ds (date) and y (value),
    so we prep that here.
    """
    daily = sales_df.groupby(sales_df['date'].dt.date).agg({
        agg_col: 'sum',
        'transaction_id': 'count',
    }).reset_index()
    
    daily.columns = ['ds', 'y', 'n_transactions']
    daily['ds'] = pd.to_datetime(daily['ds'])
    daily = daily.sort_values('ds').reset_index(drop=True)
    
    # fill any missing dates with 0 (some days might have no sales)
    full_range = pd.date_range(start=daily['ds'].min(), end=daily['ds'].max(), freq=freq)
    daily = daily.set_index('ds').reindex(full_range, fill_value=0).reset_index()
    daily.columns = ['ds', 'y', 'n_transactions']
    
    return daily
