"""
Customer Investment Optimization Platform
Main Streamlit Application Entry Point
"""
import streamlit as st

st.set_page_config(
    page_title="Customer Investment Optimization Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Customer Investment Optimization Platform")
st.markdown("**Olist Brazilian E-Commerce | 2016–2018**")

st.markdown("---")

st.markdown("""
### What This Platform Does

Most companies track revenue, orders, and customers. This platform answers the harder questions:

| Question | Where to Find It |
|----------|-----------------|
| Which customers matter most? | 📊 Executive Dashboard |
| What is each customer worth over 12 months? | 💎 CLV Intelligence |
| Who is most likely to churn? | ⚠️ Churn Intelligence |
| How much revenue are we at risk of losing? | 🔥 Revenue at Risk |
| Which customers should receive retention budget? | 🎯 Decision Engine |
| What does one specific customer look like? | 🔍 Customer Explorer |

---

### Dataset Summary
""")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Unique Customers",    "96,096",   "True customer identities")
col2.metric("Delivered Orders",    "96,478",   "Clean transaction spine")
col3.metric("Total Revenue",       "BRL 15.5M","2016–2018 period")
col4.metric("Repeat Buyer Rate",   "3.1%",     "Non-contractual marketplace")

st.markdown("---")
st.markdown("""
### How to Navigate
Use the **sidebar** to navigate between pages. Each page answers a specific business question and is self-contained.

> *Built as a Customer Investment Optimization Platform — not a Kaggle project.*
> *Every metric feeds into a business decision.*
""")

st.sidebar.markdown("## Navigation")
st.sidebar.info("Select a page above to explore the platform.")
