# Business Brief
## Customer Investment Optimization Platform

---

### The Problem

Olist — like most e-commerce marketplaces — knows its total revenue, order volumes, and customer counts. What it does not know is:

- Which specific customers are worth protecting
- Which customers are about to leave
- How much future revenue is at risk if it does nothing
- Whether a retention programme would generate positive ROI

This project builds the analytical infrastructure to answer these questions from transaction data alone — and is honest about what transaction data alone can and cannot tell you.

---

### What the Data Shows

**97.0% of Olist customers made exactly one purchase.**

This is not a data quality problem. It is the central structural fact of a high-growth marketplace operating in an emerging market with millions of first-time online shoppers. Every model in this project operates in its shadow.

| Fact | Value |
|------|-------|
| Unique customers | 93,357 |
| Single-purchase customers | 90,556 (97.0%) |
| Retained customers (returned within 365 days) | 2,728 (3.2%) |
| Total platform revenue analysed | BRL 15,422,461.77 |
| Revenue at risk (from repeat + high-CLV cohort) | BRL 13,870,000+ |
| Median time to second purchase | 28 days |
| Customers who have not returned by 90 days | 97.9% |

---

### What the Models Found

Three model families were applied. All faced the same structural constraint.

**CLV Models (BG/NBD, Random Forest, XGBoost):** All produced negative R² on the holdout period. This means they performed worse than predicting the mean for every customer. Root cause: 99.4% of holdout-period customers had zero revenue. The training signal is nearly absent.

**Churn Models (Logistic Regression, Random Forest, XGBoost):** AUC-ROC ranged from 0.536 to 0.553 — operationally indistinguishable from a coin flip. Root cause: the best available feature (total revenue) carries only 3.0% of the maximum possible mutual information with the churn label.

**Survival Analysis (Kaplan-Meier):** This succeeded. It confirmed the 28-day re-engagement window and the 97.9% attrition by 90 days — structural facts that hold regardless of model performance.

**Implication:** The models as built cannot reliably identify which specific customers will churn. What they can do is confirm the structural problem and identify *where to look* for better signals.

---

### The Decision Framework

This platform answers a layered question:

**"Given the data we have, what can we conclude, and what do we need to find out?"**

| Layer | Question | Current Answer |
|-------|----------|----------------|
| CLV Forecasting | Who is worth the most? | Historical CLV is calculable; forward-looking CLV requires better data |
| Churn Prediction | Who is about to leave? | Models near-random; directional SHAP signals (delivery experience, installments) suggest experiment targets |
| Revenue at Risk | How much could we lose? | BRL 13.87M from repeat-buyer cohort — real and structural, not model-derived |
| Decision Engine | What should we do next? | Run targeted experiments to validate retention lift before deploying budget |
| Scenario Simulation | What's the ROI? | Negative under current assumptions; positive only with confirmed lift > baseline |

---

### Target Audience

This platform is designed for use by:

- **CRM / Campaign Analytics teams** — to understand where experiment infrastructure should be built first
- **Customer Analytics teams** — to segment customers by historical value (calculable and reliable) vs. predicted future value (uncertain without behavioural data)
- **Marketing Strategy leads** — to allocate experiment budget toward the 28-day re-engagement window where causal impact is most plausible
- **Senior leadership** — to understand why BRL 13.87M in repeat-buyer revenue warrants investment in data collection, not just models

---

### Key Constraint: Missing Behavioural Data

Unlike subscription businesses (Netflix, Spotify), Olist customers have no contractual obligation to return and leave no digital trail between purchases. The transaction dataset captures what customers bought — not whether they browsed, opened emails, engaged with the app, or reviewed competitors.

This creates the core limitation: churn prediction without intent signals is nearly impossible. The path to AUC > 0.65 runs through data collection (session logs, email engagement, NPS), not through more sophisticated models on the same transaction data.

---

### What Honest Analysis Recommends

1. **Do not deploy a large retention programme based on current model scores.** AUC 0.55 models would target the wrong customers at significant cost.
2. **Run a low-cost experiment first.** A Day-14 email trigger to 2,000 recent customers costs ~BRL 2,000 and can be measured in 90 days. This experiment will either validate a lift (and justify scale) or confirm the null hypothesis (and redirect investment to data infrastructure).
3. **Invest in data collection before model sophistication.** Payment history, app sessions, email open rates, and post-purchase NPS scores would each add more predictive signal than any additional ML technique applied to the current feature set.
4. **Use historical CLV for prioritisation.** The Pareto analysis (top 20% = ~80% of revenue) is model-independent and actionable today. High-value historical customers deserve manual outreach even without a churn probability score.

---

*This brief was written to accompany the Customer Investment Optimization Platform portfolio project. All findings are grounded in actual notebook execution outputs.*
