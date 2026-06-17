"""
Page 2 — CLV Intelligence
Customer value ranking, CLV explorer, model outputs.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="CLV Intelligence", page_icon="💎", layout="wide")

ROOT      = Path(__file__).resolve().parent.parent.parent
PROCESSED = ROOT / 'data' / 'processed'

@st.cache_data
def load_data():
    clv  = pd.read_csv(PROCESSED / 'customer_clv_predictions.csv')
    feat = pd.read_parquet(PROCESSED / 'customer_behavior_features.parquet')
    return clv.merge(feat[['customer_unique_id', 'monetary', 'frequency', 'recency_days',
                             'avg_order_value', 'customer_state']], on='customer_unique_id', how='left')

st.title("💎 CLV Intelligence")
st.markdown("*12-month predicted customer lifetime value. Ensemble of BG/NBD + XGBoost.*")
st.markdown("---")

try:
    df = load_data()

    # ── KPI ──────────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Customers Scored",  f"{len(df):,}")
    k2.metric("Total Projected CLV", f"BRL {df['clv_ensemble'].sum():,.0f}")
    k3.metric("Avg CLV (12-month)", f"BRL {df['clv_ensemble'].mean():.2f}")
    k4.metric("VIP Tier (top 10%)", f"{(df['clv_tier']=='VIP').sum():,} customers")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("CLV Distribution by Tier")
        tier_stats = df.groupby('clv_tier', observed=True).agg(
            customers=('customer_unique_id','count'),
            total_clv=('clv_ensemble','sum'),
            avg_clv=('clv_ensemble','mean')
        ).reset_index()
        fig = px.bar(tier_stats, x='clv_tier', y='total_clv',
                     color='clv_tier',
                     color_discrete_map={'Low':'#94A3B8','Medium':'#22C55E','High':'#2563EB','VIP':'#7C3AED'},
                     text='customers', height=350)
        fig.update_traces(texttemplate='%{text:,} customers', textposition='outside')
        fig.update_layout(yaxis_title='Total CLV (BRL)', xaxis_title='CLV Tier', showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("P(Alive) Distribution — BG/NBD Model")
        if 'prob_alive' in df.columns:
            fig = px.histogram(df, x='prob_alive', nbins=50,
                               color_discrete_sequence=['#7C3AED'], height=350)
            fig.update_layout(xaxis_title='Probability of Being Active',
                              yaxis_title='Customers')
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Top 50 Customers by Predicted 12-Month CLV")
    top50 = (
        df.sort_values('clv_ensemble', ascending=False)
        .head(50)
        [['customer_unique_id', 'monetary', 'avg_order_value', 'frequency',
          'clv_ensemble', 'prob_alive', 'clv_tier', 'customer_state']]
        .reset_index(drop=True)
    )
    top50.columns = ['Customer ID', 'Historical Revenue', 'Avg Order Value',
                     'Orders', 'CLV (12m)', 'P(Alive)', 'CLV Tier', 'State']
    st.dataframe(
        top50.style.format({
            'Historical Revenue': 'BRL {:.2f}',
            'Avg Order Value': 'BRL {:.2f}',
            'CLV (12m)': 'BRL {:.2f}',
            'P(Alive)': '{:.3f}'
        }),
        use_container_width=True
    )

except FileNotFoundError:
    st.warning("⚠️ Run notebook 04 first to generate CLV predictions.")
