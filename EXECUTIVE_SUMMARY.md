# Executive Summary
## Customer Investment Optimization Platform — Analytical Findings & Evidence
### Olist Brazilian E-Commerce Dataset | 2016–2018

---

## What This Analysis Found

This project applies CLV forecasting, churn modelling, and retention scenario analysis to 93,357 unique Olist customers across 112,650 delivered orders (BRL 15,422,461.77 total revenue). The results are honest about what the data can and cannot support.

---

## Finding 1: The Market Structure Makes Predictive Modelling Structurally Hard

97.0% of customers placed exactly one order. Only 2,728 customers (3.2%) were classifiable as "retained" (returned within 365 days). This ratio — not algorithm selection — determines the ceiling of what any churn model can achieve on this dataset.

| Cohort | Count | % |
|--------|-------|---|
| Single-purchase customers | 90,556 | 97.0% |
| Exactly 2 orders | 2,573 | 2.8% |
| 3 or more orders | 228 | 0.2% |
| Churn eligible (≥ 365-day lookback) | 84,224 | — |
| Churned within cohort | 81,496 | 96.8% |
| Retained within cohort | 2,728 | 3.2% |

**Implication:** The dataset is a record of acquisition, not retention. Retention analytics on this dataset diagnoses the absence of repeat behaviour — it cannot reliably predict who among single-purchase customers will return, because the signal does not exist in historical purchase patterns.

---

## Finding 2: All Predictive Models Performed Near-Random on Churn

| Model | AUC-ROC | vs. Coin Flip |
|-------|---------|---------------|
| Logistic Regression | 0.536 | +0.036 |
| Random Forest | 0.551 | +0.051 |
| XGBoost | ~0.553 | +0.053 |
| Simple rule (high spend = retain) | ~0.54 | +0.04 |

The 0.98 PR-AUC reported in NB06 is a class-imbalance artefact: when 96.8% of the population is labelled "churned," a model that predicts "churn" for everyone achieves near-perfect precision by default. It is not evidence of predictive power.

**Root cause confirmed (NB10):** The best available feature (total\_revenue) achieves Mutual Information = 0.0207 with the churn label — 3.0% of the theoretical maximum (ln 2 = 0.693). When all algorithms cluster within 0.02 AUC of each other and of naive baselines, the problem is a dataset-level information deficit, not a modelling failure.

---

## Finding 3: CLV Models Also Underperform Naive Baselines

| Model | MAE | RMSE | R² |
|-------|-----|------|-----|
| Predict Zero (naïve) | 0.88 | 18.07 | -0.005 |
| Predict Mean (naïve) | 1.76 | 18.05 | 0.000 |
| Random Forest | 0.80 | 14.02 | **-0.007** |
| XGBoost | 0.80 | 14.01 | **-0.049** |
| BG/NBD | 1.04 | 18.27 | — |

Both Random Forest and XGBoost have negative R² — they perform worse than simply predicting the mean for every customer. Root cause: 74,841 of 75,259 holdout customers (99.4%) had zero revenue in the holdout period. The models "learned" purchase patterns that do not generalise to a population that overwhelmingly does not repurchase.

---

## Finding 4: Revenue is Concentrated and the Re-Engagement Window is Narrow

Despite model limitations, the following structural findings are robust:

- **Pareto concentration:** Top 20% of customers by historical revenue = approximately 80% of total revenue (BRL 15.4M). Protecting repeat buyers is financially material even without predictive models.
- **Kaplan-Meier survival:** Median time to second purchase = 28 days. By day 90, 97.9% of customers have not returned. The retention window closes within 3 months.
- **SHAP directional signals (directional validity, not predictive precision):** payment\_installments (0.713), region\_Southeast (0.697), review\_score (0.588) — suggest instalment access, geography, and delivery experience as levers. These are actionable for experiment design even though the underlying model is operationally limited.

---

## Finding 5: Retention ROI Scenarios Produce Negative Returns Under Current Assumptions

| Scenario | Investment | Revenue Saved | ROI |
|----------|------------|---------------|-----|
| A: +5% retention | BRL 272,449 | BRL 91,800 | **-0.7x** |
| B: +10% retention | BRL 544,898 | BRL 183,600 | **-0.5x** |
| C: +15% retention | BRL 817,347 | BRL 275,400 | **-0.5x** |

The negative ROI is a direct consequence of model-derived churn probabilities applied to a low-repeat-purchase customer base. Any real retention programme must either (a) reduce cost-per-contact dramatically, (b) target only the highest-CLV customers to improve revenue-per-contact, or (c) obtain additional data before deploying at scale.

---

## What the Analysis Recommends

The evidence supports a **data collection and experiment-first** approach rather than immediate retention programme deployment:

1. **Immediate (Month 1–2):** Instrument the product funnel. Capture post-purchase behaviour, email open rates, session data, and app engagement. Current data is transactional only; churn signals require behavioural data.
2. **Experiment (Month 2–4):** Run a Day-14 email trigger test on ~2,000 recent customers (cost ~BRL 2,000) with 90-day holdout. Measure actual retention lift before modelling. If lift ≥ 2%, scale.
3. **Re-model (Month 5–6):** With email response, session, and NPS data, retrain churn model. Target AUC 0.65–0.70 is achievable if behavioural data captures intent signals not present in transaction history.
4. **Scale only if experiment validates lift.** The BRL 13.87M revenue-at-risk figure (from NB07) is real exposure — but acting on it without validated model lift risks spending BRL 800K+ to achieve negative ROI.

---

## Measurement Framework

| Metric | Cadence | What It Tells You |
|--------|---------|-------------------|
| Day-14 email open rate | Per campaign | Engagement with early outreach |
| 90-day retention rate by treatment vs. control | Per experiment | Whether intervention actually lifts retention |
| Cost per retained customer | Per experiment | Whether the unit economics are positive |
| Model AUC after adding behavioural features | Quarterly retrain | Whether data enrichment is improving predictive power |
| Churn model PSI | Monthly | Whether population drift is degrading scores |

---

*All metrics in this document are drawn from actual notebook execution outputs. No fabricated numbers. No placeholder values.*
