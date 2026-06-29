"""
inventory_optimizer.py - Inventory optimization using forecasted demand.

This connects the forecasting results to actual business decisions.
The goal is to recommend how much to reorder and when, so stores
don't run out of stock or sit on excess inventory.
"""

import pandas as pd
import numpy as np


def calculate_safety_stock(daily_demand_avg, daily_demand_std, lead_time, service_level=0.95):
    """
    Calculates safety stock using the standard formula.
    
    Safety stock = Z * σ_demand * √(lead_time)
    
    Where Z is the z-score for the desired service level.
    95% service level -> Z = 1.645
    
    Parameters:
        daily_demand_avg: Average daily demand
        daily_demand_std: Standard deviation of daily demand
        lead_time: Lead time in days
        service_level: Target service level (default 95%)
    
    Returns:
        Safety stock quantity
    """
    from scipy import stats
    
    z_score = stats.norm.ppf(service_level)
    safety_stock = z_score * daily_demand_std * np.sqrt(lead_time)
    
    return max(0, round(safety_stock))


def calculate_eoq(annual_demand, ordering_cost=50, holding_cost_pct=0.25, unit_cost=10):
    """
    Economic Order Quantity (EOQ) — classic inventory formula.
    
    EOQ = √(2 * D * S / H)
    
    Where:
        D = Annual demand
        S = Cost per order (fixed ordering cost)
        H = Annual holding cost per unit
    
    This tells us the optimal order quantity that minimizes total cost.
    """
    holding_cost = holding_cost_pct * unit_cost
    
    if holding_cost <= 0 or annual_demand <= 0:
        return 0
    
    eoq = np.sqrt((2 * annual_demand * ordering_cost) / holding_cost)
    
    return max(1, round(eoq))


def calculate_reorder_point(daily_demand_avg, lead_time, safety_stock):
    """
    Reorder point = (daily demand × lead time) + safety stock
    
    When inventory drops to this level, place a new order.
    """
    rop = (daily_demand_avg * lead_time) + safety_stock
    return max(1, round(rop))


def optimize_inventory(inventory_df, sales_df, forecast_daily_demand=None):
    """
    Main optimization function — computes recommendations for each product-store combo.
    
    This is where everything comes together. We use historical sales data
    (and optionally forecasted demand) to compute optimal stock levels.
    
    Returns:
        DataFrame with optimization recommendations
    """
    results = []
    
    for _, row in inventory_df.iterrows():
        product_id = row['product_id']
        store_id = row['store_id']
        
        # get historical sales for this product-store
        product_sales = sales_df[
            (sales_df['product_id'] == product_id) & 
            (sales_df['store_id'] == store_id)
        ]
        
        if len(product_sales) == 0:
            # no sales history — use defaults
            daily_avg = 0.5
            daily_std = 0.3
        else:
            # compute daily demand
            daily = product_sales.groupby(product_sales['date'].dt.date)['quantity'].sum()
            daily_avg = daily.mean()
            daily_std = daily.std() if len(daily) > 1 else daily_avg * 0.3
        
        lead_time = row['lead_time_days']
        unit_cost = row['unit_cost']
        current_stock = row['current_stock']
        
        # compute optimization metrics
        safety_stock = calculate_safety_stock(daily_avg, daily_std, lead_time)
        annual_demand = daily_avg * 365
        eoq = calculate_eoq(annual_demand, unit_cost=unit_cost)
        reorder_point = calculate_reorder_point(daily_avg, lead_time, safety_stock)
        
        # days of supply remaining
        days_of_supply = current_stock / max(daily_avg, 0.01)
        
        # determine action
        if current_stock <= reorder_point:
            action = 'REORDER NOW'
            urgency = 'High'
        elif current_stock <= reorder_point * 1.2:
            action = 'REORDER SOON'
            urgency = 'Medium'
        elif current_stock > daily_avg * 60:
            action = 'OVERSTOCKED'
            urgency = 'Low'
        else:
            action = 'ADEQUATE'
            urgency = 'None'
        
        results.append({
            'product_id': product_id,
            'store_id': store_id,
            'category': row['category'],
            'current_stock': current_stock,
            'daily_demand_avg': round(daily_avg, 2),
            'daily_demand_std': round(daily_std, 2),
            'safety_stock': safety_stock,
            'reorder_point': reorder_point,
            'eoq': eoq,
            'days_of_supply': round(days_of_supply, 1),
            'recommended_order_qty': eoq if current_stock <= reorder_point else 0,
            'action': action,
            'urgency': urgency,
        })
    
    return pd.DataFrame(results)


def compute_inventory_kpis(optimization_df):
    """
    Computes high-level KPIs for inventory health across the business.
    These go on the dashboard overview page.
    """
    total_items = len(optimization_df)
    
    kpis = {
        'total_sku_store_combos': total_items,
        'reorder_now_count': (optimization_df['action'] == 'REORDER NOW').sum(),
        'reorder_now_pct': (optimization_df['action'] == 'REORDER NOW').mean() * 100,
        'reorder_soon_count': (optimization_df['action'] == 'REORDER SOON').sum(),
        'overstocked_count': (optimization_df['action'] == 'OVERSTOCKED').sum(),
        'overstocked_pct': (optimization_df['action'] == 'OVERSTOCKED').mean() * 100,
        'adequate_count': (optimization_df['action'] == 'ADEQUATE').sum(),
        'avg_days_of_supply': optimization_df['days_of_supply'].mean(),
        'total_recommended_orders': (optimization_df['recommended_order_qty'] > 0).sum(),
    }
    
    return kpis


def simulate_stockout_risk(optimization_df, days_ahead=14):
    """
    Simulates which products are at risk of stocking out in the next N days.
    
    Simple projection: if days_of_supply < days_ahead, it's at risk.
    This is a simplified model — real retailers would use probabilistic simulation.
    """
    at_risk = optimization_df[optimization_df['days_of_supply'] < days_ahead].copy()
    at_risk = at_risk.sort_values('days_of_supply')
    
    at_risk['estimated_stockout_date'] = pd.Timestamp.now() + pd.to_timedelta(
        at_risk['days_of_supply'], unit='D'
    )
    
    return at_risk
