"""
Page 3 — Churn Intelligence
High-risk customers, churn score distribution, SHAP insights.
"""
import os
import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils import PROCESSED, debug_paths

st.set_page_config(page_title="Churn Intelligence", page_icon="⚠️", layout="wide")

@st.cache_data
def load_churn():
    churn = pd.read_csv(PROCESSED / "customer_churn_scores.csv")
    rar   = pd.read_csv(PROCESSED / "revenue_at_risk.csv",
                        usecols=["customer_unique_id", "monetary", "avg_order_value",
                                  "avg_review_score", "frequency"])
    return churn.merge(rar, on="customer_unique_id", how="left")

@st.cache_data
def load_shap():
    shap_path = PROCESSED / "shap_feature_importance.csv"
    if shap_path.exists():
        return pd.read_csv(shap_path)
    return None

st.title("⚠️ Churn Intelligence")
st.markdown("*Who is churning and why? XGBoost classifier with SHAP explanations.*")
st.markdown("---")

with st.expander("🔧 Path Debug", expanded=False):
    st.write("Current working directory:", os.getcwd())
    st.write("Resolved PROCESSED path:", str(PROCESSED))
    st.write("customer_churn_scores.csv exists:", (PROCESSED / "customer_churn_scores.csv").exists())
    st.write("shap_feature_importance.csv exists:", (PROCESSED / "shap_feature_importance.csv").exists())
    st.write("revenue_at_risk.csv exists:", (PROCESSED / "revenue_at_risk.csv").exists())

try:
    df = load_churn()
    shap_df = load_shap()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Customers Scored",      f"{len(df):,}")
    k2.metric("Avg Churn Probability", f"{df['churn_probability'].mean():.1%}")
    k3.metric("Critical Risk (>80%)",  f"{(df['churn_probability'] > 0.8).sum():,}")
    k4.metric("Churned (Actual)",
              f"{df['churned'].sum():,}" if "churned" in df.columns else "N/A")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Churn Probability Distribution")
        fig = px.histogram(df, x="churn_probability", nbins=50,
                           color_discrete_sequence=["#DC2626"], height=350)
        fig.add_vline(x=0.5, line_dash="dash", line_color="black",
                      annotation_text="Threshold 0.5")
        fig.update_layout(xaxis_title="Churn Probability", yaxis_title="Customers")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("SHAP Feature Importance — Why Customers Churn")
        if shap_df is not None:
            fig = px.bar(
                shap_df.head(12).sort_values("mean_shap"),
                x="mean_shap", y="feature", orientation="h",
                color_discrete_sequence=["#DC2626"], height=350,
            )
            fig.update_layout(xaxis_title="Mean |SHAP Value|", yaxis_title="Feature")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("SHAP feature importance file not found. Run notebook 06 to generate it.")

    st.markdown("---")
    st.subheader("High-Risk Customers")
    col_a, col_b = st.columns(2)
    threshold = col_a.slider("Churn Probability Threshold", 0.0, 1.0, 0.7, 0.05)

    tier_options = (df["churn_risk_tier"].dropna().unique().tolist()
                    if "churn_risk_tier" in df.columns else [])
    tier_filter = col_b.multiselect("Churn Risk Tier", options=tier_options,
                                     default=tier_options)

    filtered = df[df["churn_probability"] >= threshold]
    if tier_filter and "churn_risk_tier" in filtered.columns:
        filtered = filtered[filtered["churn_risk_tier"].isin(tier_filter)]

    st.markdown(f"**{len(filtered):,} customers** match the selected criteria")

    display_cols = ["customer_unique_id", "monetary", "avg_order_value", "frequency",
                    "avg_review_score", "churn_probability", "churn_risk_tier"]
    display_cols = [c for c in display_cols if c in filtered.columns]

    st.dataframe(
        filtered[display_cols].sort_values("churn_probability", ascending=False)
        .head(200).reset_index(drop=True)
        .style.format({
            "monetary": "BRL {:.2f}",
            "avg_order_value": "BRL {:.2f}",
            "avg_review_score": "{:.2f}",
            "churn_probability": "{:.3f}",
        }),
        use_container_width=True,
    )

except FileNotFoundError as e:
    st.error(f"⚠️ File not found: {e}")
    st.info("Run notebook 06 first to generate churn scores.")
except Exception as e:
    st.error(f"Unexpected error: {type(e).__name__}: {e}")
