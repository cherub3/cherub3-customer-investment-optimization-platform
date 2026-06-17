"""
Page 6 — Customer Explorer
Search by customer_unique_id. Full profile: CLV, churn, RAR, segment, recommendation.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Customer Explorer", page_icon="🔍", layout="wide")

ROOT      = Path(__file__).resolve().parent.parent.parent
PROCESSED = ROOT / 'data' / 'processed'
DECISION  = ROOT / 'data' / 'decision_outputs'

@st.cache_data
def load_all():
    action = pd.read_csv(DECISION / 'customer_action_plan.csv')
    feat   = pd.read_parquet(PROCESSED / 'customer_behavior_features.parquet')
    surv   = pd.read_csv(PROCESSED / 'survival_analysis.csv')
    return action, feat, surv

SEGMENT_COLORS = {
    'VIP_AT_RISK':         '#EF4444',
    'LOYAL_CORE':          '#16A34A',
    'FUTURE_CHAMPIONS':    '#2563EB',
    'DORMANT_VALUE':       '#D97706',
    'LOW_VALUE_TRANSIENT': '#94A3B8',
}

st.title("🔍 Customer Explorer")
st.markdown("*Search any customer by ID to see their complete profile, CLV, churn risk, and recommended action.*")
st.markdown("---")

try:
    action, feat, surv = load_all()
    merged = action.merge(
        feat[['customer_unique_id', 'avg_review_score', 'unique_categories', 'avg_installments',
               'avg_freight_pct', 'used_credit_card', 'used_boleto', 'customer_state',
               'customer_region', 'frequency', 'recency_days', 'is_repeat_buyer',
               'avg_days_between_orders']],
        on='customer_unique_id', how='left'
    )
    merged = merged.merge(
        surv[['customer_unique_id', 'duration', 'event_observed']],
        on='customer_unique_id', how='left'
    )

    # ── Search box ────────────────────────────────────────────────────────
    col_search, col_random = st.columns([4, 1])
    with col_search:
        search_id = st.text_input(
            "Enter customer_unique_id (or leave blank and click Random):",
            placeholder="e.g. 861eff4711a542e4b93843c6dd7febb0"
        )
    with col_random:
        st.markdown("&nbsp;")
        if st.button("🎲 Random Customer"):
            search_id = merged.sample(1)['customer_unique_id'].values[0]
            st.session_state['last_customer'] = search_id

    if not search_id and 'last_customer' in st.session_state:
        search_id = st.session_state['last_customer']

    if search_id:
        result = merged[merged['customer_unique_id'].str.startswith(search_id.strip()[:10])]

        if len(result) == 0:
            st.error(f"No customer found matching: `{search_id}`")
        else:
            row = result.iloc[0]
            seg = row.get('decision_segment', 'UNKNOWN')
            color = SEGMENT_COLORS.get(seg, '#94A3B8')

            # ── Header ────────────────────────────────────────────────────
            st.markdown(f"## Customer: `{row['customer_unique_id'][:20]}...`")
            st.markdown(
                f"<span style='background:{color};color:white;padding:4px 12px;border-radius:6px;"
                f"font-weight:bold'>{seg.replace('_',' ')}</span>&nbsp;&nbsp;"
                f"**Recommended Action:** `{row.get('recommended_action','N/A')}`",
                unsafe_allow_html=True
            )
            st.markdown("---")

            # ── KPI Cards ─────────────────────────────────────────────────
            k1, k2, k3, k4, k5 = st.columns(5)
            k1.metric("Total Revenue",      f"BRL {row.get('monetary', 0):.2f}")
            k2.metric("CLV (12-month)",     f"BRL {row.get('clv_ensemble', 0):.2f}")
            k3.metric("Churn Probability",  f"{row.get('churn_probability', 0):.1%}")
            k4.metric("Revenue at Risk",    f"BRL {row.get('revenue_at_risk', 0):.2f}")
            k5.metric("Rec. Investment",    f"BRL {row.get('recommended_investment', 0):.2f}")

            st.markdown("---")
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Purchase Profile")
                profile = {
                    "Orders":                   int(row.get('frequency', 0)),
                    "Recency (days)":           int(row.get('recency_days', 0)),
                    "Avg Order Value":          f"BRL {row.get('avg_order_value', 0):.2f}",
                    "Avg Review Score":         f"{row.get('avg_review_score', 0):.2f} / 5.0",
                    "Unique Categories":        int(row.get('unique_categories', 0)),
                    "Payment Installments":     f"{row.get('avg_installments', 0):.1f}",
                    "Used Credit Card":         "Yes" if row.get('used_credit_card', 0) else "No",
                    "State":                    str(row.get('customer_state', 'N/A')),
                    "Region":                   str(row.get('customer_region', 'N/A')),
                    "Is Repeat Buyer":          "Yes" if row.get('is_repeat_buyer', 0) else "No",
                }
                for k, v in profile.items():
                    st.markdown(f"- **{k}:** {v}")

            with col2:
                st.subheader("Risk & Investment Detail")

                # Gauge chart for churn probability
                churn_prob = float(row.get('churn_probability', 0))
                fig = go.Figure(go.Indicator(
                    mode='gauge+number',
                    value=churn_prob * 100,
                    number={'suffix': '%'},
                    title={'text': 'Churn Probability'},
                    gauge={
                        'axis': {'range': [0, 100]},
                        'bar':  {'color': '#DC2626' if churn_prob > 0.7 else '#EAB308' if churn_prob > 0.4 else '#16A34A'},
                        'steps': [
                            {'range': [0, 40],  'color': '#DCFCE7'},
                            {'range': [40, 70], 'color': '#FEF9C3'},
                            {'range': [70, 100],'color': '#FEE2E2'},
                        ]
                    }
                ))
                fig.update_layout(height=280)
                st.plotly_chart(fig, use_container_width=True)

                # Expected ROI
                inv   = float(row.get('recommended_investment', 0))
                saved = float(row.get('expected_revenue_saved', 0))
                if inv > 0:
                    roi = (saved - inv) / inv
                    st.metric("Expected ROI on Retention Spend", f"{roi:.1f}x",
                              delta=f"BRL {saved - inv:.2f} net benefit")
                else:
                    st.info("No direct investment recommended for this customer.")

            # Survival context
            duration = row.get('duration', np.nan)
            event    = row.get('event_observed', np.nan)
            if not pd.isna(duration):
                st.markdown("---")
                st.subheader("Survival Analysis Context")
                if event == 1:
                    st.success(f"✅ This customer made a second purchase {int(duration)} days after their first.")
                else:
                    st.warning(f"⏳ This customer has not made a second purchase in {int(duration)} days (censored).")
    else:
        st.info("Enter a customer ID above, or click **Random Customer** to explore a random profile.")

except FileNotFoundError:
    st.warning("⚠️ Run all notebooks first to generate required output files.")
