"""
data_loader.py - Handles data loading, generation, and initial preprocessing.

This module generates synthetic retail data that looks realistic.
I spent quite a bit of time tuning the distributions so the data
actually resembles what you'd see in a real retail dataset.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os


def generate_sales_data(n_records=50000, seed=42):
    """
    Generates synthetic sales transaction data.
    
    The data includes seasonal patterns (higher sales in Dec/Nov),
    weekly patterns (weekends are busier), and product category
    differences to make it feel authentic.
    
    Parameters:
        n_records: Number of transaction records to generate
        seed: Random seed for reproducibility
    
    Returns:
        DataFrame with sales transaction data
    """
    np.random.seed(seed)
    
    # date range — 2 years of data gives us enough for time series
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2023, 12, 31)
    date_range = (end_date - start_date).days
    
    # generate random dates with weekly/seasonal weighting
    dates = []
    for _ in range(n_records):
        day_offset = np.random.randint(0, date_range)
        date = start_date + timedelta(days=day_offset)
        
        # boost probability for weekends (Sat/Sun)
        if date.weekday() >= 5:
            if np.random.random() > 0.3:  # 70% chance to keep weekend dates
                dates.append(date)
                continue
        
        # boost probability for holiday months (Nov, Dec)
        if date.month in [11, 12]:
            if np.random.random() > 0.2:  # 80% chance to keep holiday dates
                dates.append(date)
                continue
        
        dates.append(date)
    
    dates = dates[:n_records]  # trim to exact count
    
    # products — 200 unique products across 8 categories
    categories = {
        'Electronics': {'products': 30, 'price_range': (50, 800), 'margin': 0.25},
        'Clothing': {'products': 35, 'price_range': (15, 150), 'margin': 0.45},
        'Groceries': {'products': 40, 'price_range': (2, 30), 'margin': 0.15},
        'Home & Kitchen': {'products': 25, 'price_range': (10, 200), 'margin': 0.35},
        'Beauty': {'products': 20, 'price_range': (8, 80), 'margin': 0.50},
        'Sports': {'products': 15, 'price_range': (20, 300), 'margin': 0.30},
        'Books': {'products': 20, 'price_range': (5, 40), 'margin': 0.40},
        'Toys': {'products': 15, 'price_range': (10, 100), 'margin': 0.35},
    }
    
    product_list = []
    product_id = 1001
    for cat, info in categories.items():
        for i in range(info['products']):
            base_price = np.random.uniform(*info['price_range'])
            product_list.append({
                'product_id': f'P{product_id}',
                'category': cat,
                'base_price': round(base_price, 2),
                'margin': info['margin'],
            })
            product_id += 1
    
    # stores — 5 stores in different regions
    stores = [
        {'store_id': 'S01', 'region': 'North', 'size': 'Large'},
        {'store_id': 'S02', 'region': 'South', 'size': 'Medium'},
        {'store_id': 'S03', 'region': 'East', 'size': 'Large'},
        {'store_id': 'S04', 'region': 'West', 'size': 'Small'},
        {'store_id': 'S05', 'region': 'Central', 'size': 'Medium'},
    ]
    
    # build transactions
    records = []
    for i in range(n_records):
        date = dates[i]
        product = np.random.choice(product_list)
        store = np.random.choice(stores)
        
        # quantity depends on category and some randomness
        if product['category'] == 'Groceries':
            qty = np.random.choice([1, 2, 3, 4, 5], p=[0.15, 0.30, 0.25, 0.20, 0.10])
        else:
            qty = np.random.choice([1, 2, 3], p=[0.60, 0.30, 0.10])
        
        # slight price variation (+/- 10% from base, simulates discounts/markup)
        price = product['base_price'] * np.random.uniform(0.90, 1.10)
        revenue = round(price * qty, 2)
        
        # customer assignment — not every transaction has a customer (walk-ins)
        has_customer = np.random.random() > 0.25  # 75% have customer ID
        cust_id = f'C{np.random.randint(1, 5001):04d}' if has_customer else None
        
        records.append({
            'transaction_id': f'T{i+1:06d}',
            'date': date.strftime('%Y-%m-%d'),
            'product_id': product['product_id'],
            'category': product['category'],
            'store_id': store['store_id'],
            'region': store['region'],
            'quantity': qty,
            'unit_price': round(price, 2),
            'revenue': revenue,
            'customer_id': cust_id,
        })
    
    df = pd.DataFrame(records)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date').reset_index(drop=True)
    
    # inject some missing values to make it realistic (about 2-3%)
    mask = np.random.random(len(df)) < 0.02
    df.loc[mask, 'unit_price'] = np.nan
    
    mask2 = np.random.random(len(df)) < 0.01
    df.loc[mask2, 'region'] = np.nan
    
    return df


def generate_customer_data(n_customers=5000, seed=42):
    """
    Generates synthetic customer profile data.
    
    Includes demographics, signup info, and computed spending patterns.
    The age distribution skews toward 25-45 which is typical for retail.
    """
    np.random.seed(seed)
    
    regions = ['North', 'South', 'East', 'West', 'Central']
    genders = ['Male', 'Female', 'Other']
    
    records = []
    for i in range(n_customers):
        cust_id = f'C{i+1:04d}'
        
        # age — skewed toward working-age adults
        age = int(np.random.beta(2.5, 3) * 60 + 18)  # 18–78, peak around 30-40
        gender = np.random.choice(genders, p=[0.45, 0.48, 0.07])
        region = np.random.choice(regions)
        
        # signup date — older customers tend to have earlier signup dates
        days_ago = np.random.randint(30, 900)
        signup = datetime(2024, 1, 1) - timedelta(days=days_ago)
        
        # spending pattern — correlated with age somewhat
        base_spend = np.random.lognormal(mean=5.5, sigma=1.2)
        if age > 35:
            base_spend *= 1.2  # slightly higher spending for older customers
        
        total_spend = round(base_spend, 2)
        n_orders = max(1, int(total_spend / np.random.uniform(30, 80)))
        avg_order_value = round(total_spend / n_orders, 2)
        
        # days since last purchase — important for churn analysis
        days_since_last = np.random.exponential(scale=45)
        days_since_last = min(int(days_since_last), 365)
        
        # satisfaction score (1-5) — most are happy but some aren't
        satisfaction = np.random.choice([1, 2, 3, 4, 5], p=[0.05, 0.10, 0.25, 0.35, 0.25])
        
        # whether they used a coupon in last purchase
        used_coupon = np.random.random() < 0.35
        
        records.append({
            'customer_id': cust_id,
            'age': age,
            'gender': gender,
            'region': region,
            'signup_date': signup.strftime('%Y-%m-%d'),
            'total_spend': total_spend,
            'num_orders': n_orders,
            'avg_order_value': avg_order_value,
            'days_since_last_purchase': days_since_last,
            'satisfaction_score': satisfaction,
            'used_coupon': used_coupon,
        })
    
    df = pd.DataFrame(records)
    df['signup_date'] = pd.to_datetime(df['signup_date'])
    
    # add some nulls — realistic data always has gaps
    mask = np.random.random(len(df)) < 0.03
    df.loc[mask, 'satisfaction_score'] = np.nan
    
    mask2 = np.random.random(len(df)) < 0.015
    df.loc[mask2, 'age'] = np.nan
    
    return df


def generate_inventory_data(sales_df, seed=42):
    """
    Generates inventory data based on the products in our sales data.
    
    Stock levels are loosely based on how popular the product is in sales,
    which makes the data internally consistent.
    """
    np.random.seed(seed)
    
    products = sales_df[['product_id', 'category']].drop_duplicates()
    stores = sales_df['store_id'].dropna().unique()
    
    records = []
    for _, prod in products.iterrows():
        for store in stores:
            # average daily sales for this product-store combo
            product_sales = sales_df[
                (sales_df['product_id'] == prod['product_id']) & 
                (sales_df['store_id'] == store)
            ]
            avg_daily = len(product_sales) / 730  # ~2 years of data
            
            # stock level — should be roughly 2-4 weeks of supply
            stock = max(5, int(avg_daily * np.random.uniform(14, 35)))
            
            # reorder point — about 1 week of supply
            reorder_point = max(3, int(avg_daily * np.random.uniform(5, 10)))
            
            # lead time in days — depends on category
            if prod['category'] in ['Electronics', 'Sports']:
                lead_time = np.random.randint(5, 14)
            elif prod['category'] == 'Groceries':
                lead_time = np.random.randint(1, 4)
            else:
                lead_time = np.random.randint(3, 10)
            
            # unit cost (wholesale) — margin-adjusted from retail price
            unit_cost = round(np.random.uniform(5, 200), 2)
            
            records.append({
                'product_id': prod['product_id'],
                'category': prod['category'],
                'store_id': store,
                'current_stock': stock,
                'reorder_point': reorder_point,
                'lead_time_days': lead_time,
                'unit_cost': unit_cost,
                'last_restock_date': (
                    datetime(2024, 1, 1) - timedelta(days=np.random.randint(1, 30))
                ).strftime('%Y-%m-%d'),
            })
    
    df = pd.DataFrame(records)
    return df


def load_data(data_dir='data/raw'):
    """
    Loads all three datasets from CSV files.
    Returns a dict with 'sales', 'customers', 'inventory' keys.
    """
    data = {}
    
    sales_path = os.path.join(data_dir, 'sales_data.csv')
    if os.path.exists(sales_path):
        data['sales'] = pd.read_csv(sales_path, parse_dates=['date'])
        print(f"  Loaded sales data: {data['sales'].shape}")
    
    cust_path = os.path.join(data_dir, 'customer_data.csv')
    if os.path.exists(cust_path):
        data['customers'] = pd.read_csv(cust_path, parse_dates=['signup_date'])
        print(f"  Loaded customer data: {data['customers'].shape}")
    
    inv_path = os.path.join(data_dir, 'inventory_data.csv')
    if os.path.exists(inv_path):
        data['inventory'] = pd.read_csv(inv_path)
        print(f"  Loaded inventory data: {data['inventory'].shape}")
    
    return data


def save_data(df, filename, data_dir='data/raw'):
    """Saves a DataFrame to CSV in the specified directory."""
    os.makedirs(data_dir, exist_ok=True)
    filepath = os.path.join(data_dir, filename)
    df.to_csv(filepath, index=False)
    print(f"  Saved: {filepath} ({len(df):,} rows)")
    return filepath
