"""
Page 2 — CLV Intelligence
Customer value ranking, CLV explorer, model outputs.
"""
import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils import PROCESSED, debug_paths

st.set_page_config(page_title="CLV Intelligence", page_icon="💎", layout="wide")

@st.cache_data
def load_data():
    clv = pd.read_csv(PROCESSED / "customer_clv_predictions.csv")
    rar = pd.read_csv(PROCESSED / "revenue_at_risk.csv",
                      usecols=["customer_unique_id", "monetary", "frequency",
                                "recency_days", "avg_order_value", "customer_state"])
    return clv.merge(rar, on="customer_unique_id", how="left")

st.title("💎 CLV Intelligence")
st.markdown("*12-month predicted customer lifetime value. Ensemble of BG/NBD + XGBoost.*")
st.markdown("---")

with st.expander("🔧 Path Debug", expanded=False):
    st.write("Current working directory:", os.getcwd())
    st.write("Resolved PROCESSED path:", str(PROCESSED))
    st.write("customer_clv_predictions.csv exists:", (PROCESSED / "customer_clv_predictions.csv").exists())
    st.write("revenue_at_risk.csv exists:", (PROCESSED / "revenue_at_risk.csv").exists())

try:
    df = load_data()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Customers Scored",    f"{len(df):,}")
    k2.metric("Total Projected CLV", f"BRL {df['clv_ensemble'].sum():,.0f}")
    k3.metric("Avg CLV (12-month)",  f"BRL {df['clv_ensemble'].mean():.2f}")
    k4.metric("VIP Tier (top 10%)",  f"{(df['clv_tier']=='VIP').sum():,} customers")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("CLV Distribution by Tier")
        tier_stats = df.groupby("clv_tier", observed=True).agg(
            customers=("customer_unique_id", "count"),
            total_clv=("clv_ensemble", "sum"),
        ).reset_index()
        fig = px.bar(tier_stats, x="clv_tier", y="total_clv",
                     color="clv_tier",
                     color_discrete_map={"Low": "#94A3B8", "Medium": "#22C55E",
                                          "High": "#2563EB", "VIP": "#7C3AED"},
                     text="customers", height=350)
        fig.update_traces(texttemplate="%{text:,} customers", textposition="outside")
        fig.update_layout(yaxis_title="Total CLV (BRL)", xaxis_title="CLV Tier",
                          showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("P(Alive) Distribution — BG/NBD Model")
        if "prob_alive" in df.columns:
            fig = px.histogram(df, x="prob_alive", nbins=50,
                               color_discrete_sequence=["#7C3AED"], height=350)
            fig.update_layout(xaxis_title="Probability of Being Active",
                              yaxis_title="Customers")
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Top 50 Customers by Predicted 12-Month CLV")
    display_cols = ["customer_unique_id", "monetary", "avg_order_value", "frequency",
                    "clv_ensemble", "prob_alive", "clv_tier", "customer_state"]
    display_cols = [c for c in display_cols if c in df.columns]
    top50 = df.sort_values("clv_ensemble", ascending=False).head(50)[display_cols].reset_index(drop=True)
    st.dataframe(
        top50.style.format({
            "monetary": "BRL {:.2f}",
            "avg_order_value": "BRL {:.2f}",
            "clv_ensemble": "BRL {:.2f}",
            "prob_alive": "{:.3f}",
        }),
        use_container_width=True,
    )

except FileNotFoundError as e:
    st.error(f"⚠️ File not found: {e}")
    st.info("Run notebook 04 first to generate CLV predictions.")
except Exception as e:
    st.error(f"Unexpected error: {type(e).__name__}: {e}")
