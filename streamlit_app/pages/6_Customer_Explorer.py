"""
Page 6 — Customer Explorer
Search by customer_unique_id. Full profile: CLV, churn, RAR, segment, recommendation.
"""
import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils import PROCESSED, DECISION

st.set_page_config(page_title="Customer Explorer", page_icon="🔍", layout="wide")

@st.cache_data
def load_all():
    action = pd.read_csv(DECISION  / "customer_action_plan.csv")
    rar    = pd.read_csv(PROCESSED / "revenue_at_risk.csv",
                         usecols=["customer_unique_id", "avg_review_score", "frequency",
                                   "recency_days", "is_repeat_buyer", "customer_region",
                                   "avg_order_value"])
    merged = action.merge(rar, on="customer_unique_id", how="left")

    surv_path = PROCESSED / "survival_analysis.csv"
    if surv_path.exists():
        surv = pd.read_csv(surv_path,
                           usecols=["customer_unique_id", "duration", "event_observed"])
        merged = merged.merge(surv, on="customer_unique_id", how="left")

    return merged

SEGMENT_COLORS = {
    "VIP_AT_RISK":         "#EF4444",
    "LOYAL_CORE":          "#16A34A",
    "FUTURE_CHAMPIONS":    "#2563EB",
    "DORMANT_VALUE":       "#D97706",
    "LOW_VALUE_TRANSIENT": "#94A3B8",
}

st.title("🔍 Customer Explorer")
st.markdown("*Search any customer by ID to see their complete profile, CLV, churn risk, and recommended action.*")
st.markdown("---")

with st.expander("🔧 Path Debug", expanded=False):
    st.write("Current working directory:", os.getcwd())
    st.write("Resolved DECISION path:", str(DECISION))
    st.write("customer_action_plan.csv exists:", (DECISION / "customer_action_plan.csv").exists())
    st.write("revenue_at_risk.csv exists:", (PROCESSED / "revenue_at_risk.csv").exists())
    st.write("survival_analysis.csv exists:", (PROCESSED / "survival_analysis.csv").exists())

try:
    merged = load_all()

    col_search, col_random = st.columns([4, 1])
    with col_search:
        search_id = st.text_input(
            "Enter customer_unique_id (or leave blank and click Random):",
            placeholder="e.g. 861eff4711a542e4b93843c6dd7febb0",
        )
    with col_random:
        st.markdown("&nbsp;")
        if st.button("🎲 Random Customer"):
            search_id = merged.sample(1)["customer_unique_id"].values[0]
            st.session_state["last_customer"] = search_id

    if not search_id and "last_customer" in st.session_state:
        search_id = st.session_state["last_customer"]

    if search_id:
        result = merged[merged["customer_unique_id"].str.startswith(search_id.strip()[:10])]

        if len(result) == 0:
            st.error(f"No customer found matching: `{search_id}`")
        else:
            row = result.iloc[0]
            seg   = row.get("decision_segment", "UNKNOWN")
            color = SEGMENT_COLORS.get(seg, "#94A3B8")

            st.markdown(f"## Customer: `{row['customer_unique_id'][:20]}...`")
            st.markdown(
                f"<span style='background:{color};color:white;padding:4px 12px;"
                f"border-radius:6px;font-weight:bold'>{seg.replace('_',' ')}</span>"
                f"&nbsp;&nbsp;**Recommended Action:** `{row.get('recommended_action','N/A')}`",
                unsafe_allow_html=True,
            )
            st.markdown("---")

            k1, k2, k3, k4, k5 = st.columns(5)
            k1.metric("Total Revenue",     f"BRL {row.get('monetary', 0):.2f}")
            k2.metric("CLV (12-month)",    f"BRL {row.get('clv_ensemble', 0):.2f}")
            k3.metric("Churn Probability", f"{row.get('churn_probability', 0):.1%}")
            k4.metric("Revenue at Risk",   f"BRL {row.get('revenue_at_risk', 0):.2f}")
            k5.metric("Rec. Investment",   f"BRL {row.get('recommended_investment', 0):.2f}")

            st.markdown("---")
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Purchase Profile")
                profile = {
                    "Orders":               int(row.get("frequency", 0)),
                    "Recency (days)":       int(row.get("recency_days", 0)),
                    "Avg Order Value":      f"BRL {row.get('avg_order_value', 0):.2f}",
                    "Avg Review Score":     f"{row.get('avg_review_score', 0):.2f} / 5.0",
                    "State":               str(row.get("customer_state", "N/A")),
                    "Region":              str(row.get("customer_region", "N/A")),
                    "Is Repeat Buyer":     "Yes" if row.get("is_repeat_buyer", 0) else "No",
                }
                for k, v in profile.items():
                    st.markdown(f"- **{k}:** {v}")

            with col2:
                st.subheader("Risk & Investment Detail")
                churn_prob = float(row.get("churn_probability", 0))
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=churn_prob * 100,
                    number={"suffix": "%"},
                    title={"text": "Churn Probability"},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": "#DC2626" if churn_prob > 0.7
                                else "#EAB308" if churn_prob > 0.4 else "#16A34A"},
                        "steps": [
                            {"range": [0, 40],   "color": "#DCFCE7"},
                            {"range": [40, 70],  "color": "#FEF9C3"},
                            {"range": [70, 100], "color": "#FEE2E2"},
                        ],
                    },
                ))
                fig.update_layout(height=280)
                st.plotly_chart(fig, use_container_width=True)

                inv   = float(row.get("recommended_investment", 0))
                saved = float(row.get("expected_revenue_saved", 0))
                if inv > 0:
                    roi = (saved - inv) / inv
                    st.metric("Expected ROI on Retention Spend", f"{roi:.1f}x",
                              delta=f"BRL {saved - inv:.2f} net benefit")
                else:
                    st.info("No direct investment recommended for this customer.")

            duration = row.get("duration", np.nan)
            event    = row.get("event_observed", np.nan)
            if not pd.isna(duration):
                st.markdown("---")
                st.subheader("Survival Analysis Context")
                if event == 1:
                    st.success(f"✅ This customer made a second purchase {int(duration)} days after their first.")
                else:
                    st.warning(f"⏳ This customer has not made a second purchase in {int(duration)} days (censored).")
    else:
        st.info("Enter a customer ID above, or click **Random Customer** to explore a random profile.")

except FileNotFoundError as e:
    st.error(f"⚠️ File not found: {e}")
    st.info("Run all notebooks first to generate required output files.")
except Exception as e:
    st.error(f"Unexpected error: {type(e).__name__}: {e}")
