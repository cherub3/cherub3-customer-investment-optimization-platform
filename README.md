# Customer Investment Optimization Platform
### CLV, Churn Risk, Revenue-at-Risk & Retention Decision Science
### — Including Model Failure Analysis and Experiment Design

**Dataset:** Olist Brazilian E-Commerce Public Dataset (2016–2018)  
**Tech Stack:** Python · pandas · scikit-learn · XGBoost · lifetimes · lifelines · SHAP · Streamlit  
**Author:** Final-year B.Tech student | Applying for Customer / Decision / Marketing Analytics roles

---

## Project Philosophy

This is not a CLV prediction project.

This is a **decision science project** — every analytical layer answers a business question, and the analysis is honest about when the models fail to provide actionable answers. Notebooks 10–12 document model failures, baseline comparisons, and experiment designs that would be proposed in a real analytics role on Day 1.

> *"If I have a limited retention budget, where should I invest it — and what do I need to learn before I can answer that confidently?"*

---

## Honest Model Performance Summary

| Model | Metric | Value | vs. Baseline |
|-------|--------|-------|--------------|
| Random Forest (CLV) | R² | -0.007 | Worse than predicting mean |
| XGBoost (CLV) | R² | -0.049 | Worse than predicting mean |
| BG/NBD (CLV) | MAE | 1.04 | Worse than Predict Zero |
| Logistic Regression (Churn) | AUC-ROC | 0.536 | +0.036 vs. coin flip |
| Random Forest (Churn) | AUC-ROC | 0.551 | +0.051 vs. coin flip |
| XGBoost (Churn) | AUC-ROC | ~0.553 | +0.053 vs. coin flip |

All models underperformed because 97% of customers made exactly one purchase — a structural data constraint, not an algorithmic failure. Notebooks 10–12 diagnose why and propose what to do next.

---

## Key Structural Findings (Model-Independent)

| Finding | Value | Implication |
|---------|-------|-------------|
| Single-purchase customers | 97.0% (90,556) | Platform is acquisition-heavy; retention infrastructure is absent |
| Retained customers (3.2%) | 2,728 of 84,224 eligible | Churn class imbalance 30:1 — models cannot learn from minority class |
| Median time to second purchase | 28 days | Retention window is narrow; Day-14–28 is the intervention sweet spot |
| By day 90, not returned | 97.9% | After 90 days, win-back is the only option |
| Top feature MI with churn | 0.0207 (3.0% of max) | Transaction data contains almost no predictive signal for churn |
| Revenue at risk | BRL 13.87M+ | Real, structural — does not require model validity |

---

## Project Structure

```
├── dataset/                    Raw Olist CSVs (do not modify)
├── data/
│   ├── processed/              Cleaned analytical tables (parquet/csv)
│   ├── model_outputs/          Model scores and predictions
│   └── decision_outputs/       Action plans, simulations
├── notebooks/
│   ├── 01_data_engineering.ipynb           Customer identity resolution
│   ├── 02_customer_360_behavioral_features.ipynb
│   ├── 03_cohort_retention_intelligence.ipynb
│   ├── 04_clv_forecasting_model_comparison.ipynb
│   ├── 05_survival_analysis.ipynb
│   ├── 06_churn_prediction_and_shap.ipynb
│   ├── 07_revenue_at_risk_analysis.ipynb
│   ├── 08_customer_decision_engine.ipynb
│   ├── 09_executive_scenario_simulation.ipynb
│   ├── 10_model_failure_analysis.ipynb     ← Why the models failed
│   ├── 11_benchmark_and_baseline_analysis.ipynb  ← ML vs. naive baselines
│   └── 12_future_experiment_design.ipynb   ← What to propose at HSBC Month 1
├── src/
│   ├── features.py
│   ├── models.py
│   ├── evaluation.py
│   └── viz.py
├── streamlit_app/
│   ├── app.py
│   └── pages/                  6 dashboard pages
├── DATASET_ASSESSMENT.md
├── BUSINESS_BRIEF.md           Business context + honest model assessment
├── EXECUTIVE_SUMMARY.md        Key findings (including model failures)
├── PROJECT_AUDIT_REPORT.md     Full technical audit with scores /100
├── FINAL_RECRUITER_VERDICT.md  Simulated reactions from HSBC/Citi/AmEx
├── INTERVIEW_PREP.md
└── requirements.txt
```

---

## Run the Project

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run notebooks in order
Notebooks 01–09 build the analytical pipeline. Notebooks 10–12 diagnose its outputs.

**Core pipeline (must run first):** 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09  
**Diagnostic layer (run after):** 10 → 11 → 12

### 3. Launch Streamlit dashboard
```bash
cd streamlit_app
streamlit run app.py
```

---

## Analytical Layers

### Core Pipeline (NB01–NB09)
| # | Notebook | Business Question |
|---|----------|-------------------|
| 01 | Data Engineering | Who are our true unique customers? |
| 02 | Customer 360 | What behaviours distinguish high-value customers? |
| 03 | Cohort Retention | Are we retaining customers over time? |
| 04 | CLV Forecasting | What is each customer worth? (and what limits our prediction?) |
| 05 | Survival Analysis | How long before customers go dormant? |
| 06 | Churn Prediction + SHAP | Who will churn, and what features matter directionally? |
| 07 | Revenue at Risk | How much revenue could we lose? |
| 08 | Decision Engine | Which customers should receive retention investment? |
| 09 | Scenario Simulation | What is the expected ROI of retention programmes? |

### Diagnostic & Experiment Layer (NB10–NB12)
| # | Notebook | Question Answered |
|---|----------|-------------------|
| 10 | Model Failure Analysis | Why did AUC reach only 0.55 and R² go negative? |
| 11 | Benchmark & Baseline Analysis | Do ML models beat naive rules? |
| 12 | Future Experiment Design | What would I propose in Month 1 at a bank? |

---

## Critical Data Note

Olist assigns a new `customer_id` per order. The real customer key is `customer_unique_id`.  
All analysis uses `customer_unique_id`. Using `customer_id` would make every customer appear to have exactly one purchase — destroying all repeat-purchase analytics.

---

## What Makes This Project Different

Most CLV/churn portfolio projects stop at model training and report impressive-sounding metrics. This project:

1. **Ran all models and reported actual outputs** — including negative R² and near-random AUC
2. **Diagnosed why models underperformed** via baseline comparisons, feature MI analysis, and feature collapse detection (NB10–11)
3. **Proposed concrete experiments** grounded in specific notebook findings, not generic best practices (NB12)
4. **Framed conclusions in business terms** — not "the model has AUC 0.55" but "deploying this model for targeting would cost BRL 544K to save BRL 183K"

The analytical judgment demonstrated in NB10–12 is the skill set that separates a decision scientist from a model builder.

---

*Project built on real Olist data. No synthetic customers. No fabricated metrics. Model failures documented honestly.*
