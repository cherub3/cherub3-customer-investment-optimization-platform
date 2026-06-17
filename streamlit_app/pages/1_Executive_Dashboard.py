"""
Page 1 — Executive Dashboard
KPIs: Customers, Revenue, CLV, Revenue-at-Risk
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Executive Dashboard", page_icon="📊", layout="wide")

ROOT      = Path(__file__).resolve().parent.parent.parent
PROCESSED = ROOT / 'data' / 'processed'
DECISION  = ROOT / 'data' / 'decision_outputs'

@st.cache_data
def load_data():
    cust   = pd.read_parquet(PROCESSED / 'master_customer_table.parquet')
    rar    = pd.read_csv(PROCESSED / 'revenue_at_risk.csv')
    action = pd.read_csv(DECISION / 'customer_action_plan.csv')
    cohort = pd.read_csv(PROCESSED / 'cohort_summary.csv')
    return cust, rar, action, cohort

try:
    cust, rar, action, cohort = load_data()
    data_loaded = True
except FileNotFoundError:
    st.warning("⚠️ Run notebooks 01–07 first to generate output files.")
    data_loaded = False

st.title("📊 Executive Dashboard")
st.markdown("*Business-level view of customer value, retention health, and revenue risk.*")
st.markdown("---")

if data_loaded:
    # ── KPI Row ──────────────────────────────────────────────────────────
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Unique Customers",     f"{cust['customer_unique_id'].nunique():,}")
    k2.metric("Total Revenue",        f"BRL {cust['total_revenue'].sum():,.0f}")
    k3.metric("Avg CLV (12-month)",   f"BRL {rar['clv_ensemble'].mean():.2f}")
    k4.metric("Revenue at Risk",      f"BRL {rar['revenue_at_risk'].sum():,.0f}")
    k5.metric("Repeat Buyer Rate",    f"{cust['is_repeat_buyer'].mean()*100:.1f}%")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Revenue Concentration (Pareto)")
        sorted_cust = cust.sort_values('total_revenue', ascending=False).reset_index(drop=True)
        sorted_cust['cum_rev_pct']  = sorted_cust['total_revenue'].cumsum() / sorted_cust['total_revenue'].sum() * 100
        sorted_cust['cum_cust_pct'] = (sorted_cust.index + 1) / len(sorted_cust) * 100

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=sorted_cust['cum_cust_pct'], y=sorted_cust['cum_rev_pct'],
            mode='lines', name='Actual', line=dict(color='#2563EB', width=2)
        ))
        fig.add_trace(go.Scatter(x=[0,100], y=[0,100], mode='lines',
                                  name='Equal', line=dict(color='gray', dash='dash')))
        fig.update_layout(xaxis_title='Cumulative % Customers',
                          yaxis_title='Cumulative % Revenue',
                          height=350)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Decision Segment Distribution")
        if 'decision_segment' in action.columns:
            seg_counts = action['decision_segment'].value_counts().reset_index()
            seg_counts.columns = ['Segment', 'Customers']
            color_map = {
                'VIP_AT_RISK': '#EF4444', 'LOYAL_CORE': '#16A34A',
                'FUTURE_CHAMPIONS': '#2563EB', 'DORMANT_VALUE': '#D97706',
                'LOW_VALUE_TRANSIENT': '#94A3B8'
            }
            fig = px.bar(seg_counts, x='Segment', y='Customers',
                         color='Segment', color_discrete_map=color_map, height=350)
            fig.update_layout(showlegend=False, xaxis_tickangle=20)
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    col3, col4 = st.columns(2)

    with col3:
        st.subheader("Revenue at Risk by Segment")
        if 'decision_segment' in rar.columns:
            rar_seg = rar.groupby('decision_segment')['revenue_at_risk'].sum().reset_index()
            rar_seg.columns = ['Segment', 'Revenue at Risk']
            fig = px.bar(rar_seg.sort_values('Revenue at Risk', ascending=True),
                         x='Revenue at Risk', y='Segment', orientation='h',
                         color='Segment', height=350)
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    with col4:
        st.subheader("Monthly Customer Acquisition")
        if 'cohort_str' in cohort.columns:
            fig = px.bar(cohort, x='cohort_str', y='cohort_size',
                         color_discrete_sequence=['#2563EB'], height=350)
            fig.update_layout(xaxis_title='Month', yaxis_title='New Customers',
                              xaxis_tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
