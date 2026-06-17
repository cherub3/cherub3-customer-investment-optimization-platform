"""
Page 5 — Customer Decision Engine
Recommended actions, segment priorities, investment allocation.
"""
import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils import DECISION

st.set_page_config(page_title="Decision Engine", page_icon="🎯", layout="wide")

@st.cache_data
def load_data():
    action = pd.read_csv(DECISION / 'customer_action_plan.csv')
    sim    = pd.read_csv(DECISION / 'executive_decision_simulation.csv')
    return action, sim

SEGMENT_COLORS = {
    'VIP_AT_RISK':         '#EF4444',
    'LOYAL_CORE':          '#16A34A',
    'FUTURE_CHAMPIONS':    '#2563EB',
    'DORMANT_VALUE':       '#D97706',
    'LOW_VALUE_TRANSIENT': '#94A3B8',
}

PLAYBOOKS = {
    'VIP_AT_RISK':         ('RETAIN', 'Immediate personal outreach + exclusive discount. 15% of CLV budget.'),
    'LOYAL_CORE':          ('PROTECT & UPSELL', 'VIP programme + cross-sell. 5% of CLV budget.'),
    'FUTURE_CHAMPIONS':    ('NURTURE & GROW', 'Personalised recommendations + vouchers. 8% of CLV budget.'),
    'DORMANT_VALUE':       ('WIN-BACK', '3-touch email series with 20-25% discount. 10% of CLV budget.'),
    'LOW_VALUE_TRANSIENT': ('AUTOMATE', 'Automated campaigns only. No direct investment.'),
}

st.title("🎯 Customer Decision Engine")
st.markdown("*Converts CLV + Churn Risk into actionable investment decisions with expected ROI.*")
st.markdown("---")

with st.expander("🔧 Path Debug", expanded=False):
    st.write("Current working directory:", os.getcwd())
    st.write("Resolved DECISION path:", str(DECISION))
    st.write("customer_action_plan.csv exists:", (DECISION / "customer_action_plan.csv").exists())
    st.write("executive_decision_simulation.csv exists:", (DECISION / "executive_decision_simulation.csv").exists())

st.warning(
    "**⚠️ Model Limitation Disclosure (see Notebook 10–11 for full analysis)**\n\n"
    "The churn probabilities driving this engine are produced by models with AUC-ROC ≈ 0.55 — "
    "operationally near-random (coin flip = 0.50). The underlying churn classifier cannot reliably "
    "distinguish which specific customers will return vs. lapse. The 25% retention success rate "
    "assumed in ROI calculations is uncalibrated and has not been validated by A/B test.\n\n"
    "**Use this engine for:** prioritisation by historical CLV (reliable) and directional segment "
    "strategy (useful). **Do not use for:** deploying large-scale retention spend without first "
    "running a controlled experiment to validate actual lift. All three scenario ROIs are currently "
    "negative under actual model-derived assumptions."
)
st.markdown("---")

try:
    action, sim = load_data()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Customers in Plan", f"{len(action):,}")
    k2.metric("Total Recommended Investment", f"BRL {action['recommended_investment'].sum():,.0f}")
    k3.metric("Total Expected Revenue Saved",  f"BRL {action['expected_revenue_saved'].sum():,.0f}")
    total_inv = action['recommended_investment'].sum()
    total_sav = action['expected_revenue_saved'].sum()
    roi = (total_sav - total_inv) / total_inv if total_inv > 0 else 0
    k4.metric("Overall Expected ROI", f"{roi:.1f}x")

    st.markdown("---")

    # ── Segment playbooks ────────────────────────────────────────────────
    st.subheader("Segment Action Playbooks")
    for seg, (action_label, description) in PLAYBOOKS.items():
        seg_data = action[action['decision_segment'] == seg]
        count = len(seg_data)
        invest = seg_data['recommended_investment'].sum()
        rar_seg = seg_data['revenue_at_risk'].sum()
        color = SEGMENT_COLORS[seg]

        with st.expander(f"**{seg.replace('_',' ')}** — {count:,} customers | Action: {action_label}"):
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Customers",          f"{count:,}")
            col_b.metric("Recommended Budget", f"BRL {invest:,.0f}")
            col_c.metric("Revenue at Risk",    f"BRL {rar_seg:,.0f}")
            st.markdown(f"**Strategy:** {description}")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Investment Allocation by Segment")
        inv_seg = action.groupby('decision_segment')['recommended_investment'].sum().reset_index()
        inv_seg.columns = ['Segment', 'Investment']
        fig = px.pie(inv_seg, names='Segment', values='Investment',
                     color='Segment', color_discrete_map=SEGMENT_COLORS, height=350)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Executive Scenario Simulation")
        st.dataframe(sim[['Scenario', 'Retention Improvement', 'Customers Retained',
                           'Investment (BRL)', 'Revenue Saved (BRL)', 'ROI']],
                     use_container_width=True)

    st.markdown("---")
    st.subheader("📋 Full Action Plan — Filter & Export")

    seg_options = action['decision_segment'].unique().tolist()
    selected_segs = st.multiselect("Filter by Segment", seg_options, default=seg_options)
    filtered = action[action['decision_segment'].isin(selected_segs)]

    st.markdown(f"**{len(filtered):,} customers** in selected segments")
    st.dataframe(
        filtered[['customer_unique_id', 'monetary', 'clv_ensemble', 'churn_probability',
                   'revenue_at_risk', 'decision_segment', 'recommended_action',
                   'recommended_investment', 'expected_revenue_saved', 'action_priority']]
        .sort_values('action_priority')
        .head(500)
        .reset_index(drop=True)
        .style.format({
            'monetary': 'BRL {:.2f}', 'clv_ensemble': 'BRL {:.2f}',
            'churn_probability': '{:.3f}', 'revenue_at_risk': 'BRL {:.2f}',
            'recommended_investment': 'BRL {:.2f}', 'expected_revenue_saved': 'BRL {:.2f}'
        }),
        use_container_width=True
    )

    # Download
    csv = filtered.to_csv(index=False).encode('utf-8')
    st.download_button("⬇️ Download Action Plan (CSV)", csv,
                       "customer_action_plan_filtered.csv", "text/csv")

except FileNotFoundError as e:
    st.error(f"⚠️ File not found: {e}")
    st.info("Run notebooks 08–09 first to generate output files.")
except Exception as e:
    st.error(f"Unexpected error: {type(e).__name__}: {e}")
