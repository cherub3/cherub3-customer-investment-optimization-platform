"""
Feature engineering utilities shared across notebooks.
"""
import pandas as pd
import numpy as np


REGION_MAP = {
    'AC': 'North', 'AM': 'North', 'AP': 'North', 'PA': 'North',
    'RO': 'North', 'RR': 'North', 'TO': 'North',
    'AL': 'Northeast', 'BA': 'Northeast', 'CE': 'Northeast', 'MA': 'Northeast',
    'PB': 'Northeast', 'PE': 'Northeast', 'PI': 'Northeast',
    'RN': 'Northeast', 'SE': 'Northeast',
    'DF': 'Central-West', 'GO': 'Central-West', 'MS': 'Central-West', 'MT': 'Central-West',
    'ES': 'Southeast', 'MG': 'Southeast', 'RJ': 'Southeast', 'SP': 'Southeast',
    'PR': 'South', 'RS': 'South', 'SC': 'South',
}


def map_region(state_series: pd.Series) -> pd.Series:
    return state_series.map(REGION_MAP).fillna('Other')


def compute_rfm(cust_df: pd.DataFrame, snapshot_date: pd.Timestamp) -> pd.DataFrame:
    """Return customer_unique_id + recency_days, frequency, monetary."""
    rfm = cust_df[['customer_unique_id']].copy()
    rfm['recency_days'] = (snapshot_date - cust_df['last_purchase_date']).dt.days
    rfm['frequency']    = cust_df['total_orders']
    rfm['monetary']     = cust_df['total_revenue']
    return rfm


def compute_rfm_scores(rfm: pd.DataFrame, n_quantiles: int = 5) -> pd.DataFrame:
    """Add R, F, M score columns (1=worst, n_quantiles=best)."""
    rfm = rfm.copy()
    # Recency: lower = better
    rfm['R'] = pd.qcut(rfm['recency_days'], n_quantiles, labels=False, duplicates='drop')
    rfm['R'] = n_quantiles - rfm['R']   # invert
    rfm['F'] = pd.qcut(rfm['frequency'].rank(method='first'), n_quantiles, labels=False, duplicates='drop') + 1
    rfm['M'] = pd.qcut(rfm['monetary'].rank(method='first'),  n_quantiles, labels=False, duplicates='drop') + 1
    rfm['RFM_score'] = rfm['R'] + rfm['F'] + rfm['M']
    return rfm


def experience_index(avg_review: pd.Series, pct_late: pd.Series) -> pd.Series:
    review_norm = (avg_review.fillna(3) - 1) / 4
    late_norm   = 1 - pct_late.fillna(0)
    return (review_norm * 0.7 + late_norm * 0.3).round(4)
