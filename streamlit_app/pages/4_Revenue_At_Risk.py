"""
Page 4 — Revenue at Risk
Risk concentration, segment risk, waterfall view.
"""
import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils import PROCESSED, DECISION

st.set_page_config(page_title="Revenue at Risk", page_icon="🔥", layout="wide")

@st.cache_data
def load_data():
    rar    = pd.read_csv(PROCESSED / "revenue_at_risk.csv")
    action = pd.read_csv(DECISION  / "customer_action_plan.csv")
    return rar, action

st.title("🔥 Revenue at Risk")
st.markdown("*Revenue at Risk = Predicted CLV × Churn Probability. Financial exposure from potential churn.*")
st.markdown("---")

with st.expander("🔧 Path Debug", expanded=False):
    st.write("Current working directory:", os.getcwd())
    st.write("Resolved PROCESSED path:", str(PROCESSED))
    st.write("revenue_at_risk.csv exists:", (PROCESSED / "revenue_at_risk.csv").exists())
    st.write("customer_action_plan.csv exists:", (DECISION / "customer_action_plan.csv").exists())

try:
    rar, action = load_data()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Revenue at Risk",
              f"BRL {rar['revenue_at_risk'].sum():,.0f}")
    k2.metric("% CLV at Risk",
              f"{rar['revenue_at_risk'].sum() / max(rar['clv_ensemble'].sum(), 1) * 100:.1f}%")
    k3.metric("High/Critical Risk Customers",
              f"{rar['churn_risk_tier'].isin(['High Risk','Critical Risk']).sum():,}")
    k4.metric("VIP Customers at Risk",
              f"{((rar['clv_tier']=='VIP') & (rar['churn_probability']>0.5)).sum():,}")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Revenue at Risk by Churn Risk Tier")
        tier_rar = rar.groupby("churn_risk_tier", observed=True)["revenue_at_risk"].sum().reset_index()
        tier_rar.columns = ["Risk Tier", "Revenue at Risk"]
        fig = px.bar(tier_rar.sort_values("Revenue at Risk", ascending=True),
                     x="Revenue at Risk", y="Risk Tier", orientation="h",
                     color="Risk Tier",
                     color_discrete_map={
                         "Low Risk": "#22C55E", "Medium Risk": "#EAB308",
                         "High Risk": "#F97316", "Critical Risk": "#EF4444",
                     }, height=350)
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Revenue at Risk — Pareto Curve")
        rar_sorted = rar.sort_values("revenue_at_risk", ascending=False).reset_index(drop=True)
        rar_sorted["cum_rar_pct"]  = rar_sorted["revenue_at_risk"].cumsum() / rar_sorted["revenue_at_risk"].sum() * 100
        rar_sorted["cum_cust_pct"] = (rar_sorted.index + 1) / len(rar_sorted) * 100

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=rar_sorted["cum_cust_pct"], y=rar_sorted["cum_rar_pct"],
                                  mode="lines", line=dict(color="#DC2626", width=2)))
        fig.add_trace(go.Scatter(x=[0, 100], y=[0, 100], mode="lines",
                                  line=dict(color="gray", dash="dash")))
        fig.update_layout(xaxis_title="Cumulative % Customers (highest risk first)",
                          yaxis_title="Cumulative % Revenue at Risk",
                          height=350, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    col3, col4 = st.columns(2)

    with col3:
        st.subheader("Revenue at Risk by State (Top 10)")
        if "customer_state" in rar.columns:
            state_rar = (rar.groupby("customer_state")["revenue_at_risk"]
                         .sum().sort_values(ascending=False).head(10).reset_index())
            state_rar.columns = ["State", "Revenue at Risk"]
            fig = px.bar(state_rar, x="State", y="Revenue at Risk",
                         color_discrete_sequence=["#DC2626"], height=350)
            st.plotly_chart(fig, use_container_width=True)

    with col4:
        st.subheader("CLV Tier × Churn Risk — Revenue at Risk Heatmap")
        if "clv_tier" in rar.columns and "churn_risk_tier" in rar.columns:
            pivot = rar.pivot_table(
                index="clv_tier", columns="churn_risk_tier",
                values="revenue_at_risk", aggfunc="sum",
            ).fillna(0)
            fig = px.imshow(pivot, text_auto=".0f",
                            color_continuous_scale="Reds", height=350)
            fig.update_layout(xaxis_title="Churn Risk Tier", yaxis_title="CLV Tier")
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Top 50 Customers by Revenue at Risk")
    top50 = (
        action.sort_values("revenue_at_risk", ascending=False).head(50)
        [["customer_unique_id", "monetary", "clv_ensemble", "churn_probability",
          "revenue_at_risk", "decision_segment", "recommended_action"]]
        .reset_index(drop=True)
    )
    st.dataframe(
        top50.style.format({
            "monetary": "BRL {:.2f}",
            "clv_ensemble": "BRL {:.2f}",
            "churn_probability": "{:.3f}",
            "revenue_at_risk": "BRL {:.2f}",
        }),
        use_container_width=True,
    )

except FileNotFoundError as e:
    st.error(f"⚠️ File not found: {e}")
    st.info("Run notebooks 07–08 first to generate output files.")
except Exception as e:
    st.error(f"Unexpected error: {type(e).__name__}: {e}")
