# Lessons Learned
## Customer Investment Optimization Platform

---

## 1. The customer key problem was the most important discovery

Before writing a single model, recognising that `customer_id` ≠ `customer_unique_id` was the highest-leverage insight. Using the wrong key would have made every customer appear to have exactly one purchase, destroying the possibility of CLV modelling, cohort analysis, and churn prediction. This taught me to read dataset documentation carefully and validate join keys before assuming they represent what their name implies.

**Takeaway:** Schema understanding is more valuable than modelling sophistication. A perfect model on the wrong grain of data is worse than a naive model on the right one.

---

## 2. The 97% single-purchase rate is a finding, not a problem

My first instinct was to view the low repeat rate as a dataset limitation. The reframe that made the project work: this *is* the business problem. A marketplace where almost every customer buys once and leaves is exactly the scenario where a Customer Investment Optimization Platform delivers maximum value. The rare repeat buyer is the most precious asset.

**Takeaway:** Approach surprising data characteristics as business insights to explain, not as problems to work around.

---

## 3. Churn definition required domain judgement, not data

The dataset contains no "churn event." I had to decide what churn means in a non-contractual marketplace. This required: (1) looking at the survival curve to see when the probability of return flattens, (2) reasoning about business intervention timelines (90 days is long enough to observe non-return, short enough to act), and (3) excluding customers with <90 days tenure to avoid biasing labels. No amount of modelling sophistication substitutes for this upstream definition work.

**Takeaway:** Always define the business concept precisely before writing the model. Ambiguous labels produce ambiguous models.

---

## 4. Evaluation metric choice is a business decision

Using accuracy for a 97% churned dataset would give 97% accuracy for a model that predicts "churned" for everyone — a useless model. Choosing PR-AUC and F1-score over accuracy is not just a technical choice — it reflects a business decision about what kind of error costs more: missing a churner (false negative) vs incorrectly flagging a loyal customer (false positive). This required thinking about the downstream business action, not just the model's output.

**Takeaway:** The right evaluation metric is determined by business consequences, not model convention.

---

## 5. SHAP turned a black box into a business tool

Without SHAP, the XGBoost churn model would tell a marketing manager "this customer has 75% churn probability." With SHAP, it tells them "this customer had a 5-day delivery delay (+0.12 impact), gave a 2-star review (+0.18 impact), and spent only BRL 45 on their first order (+0.06 impact)." The recommendation changes: instead of a discount voucher, it's a service recovery gesture. SHAP made the model actionable, not just predictive.

**Takeaway:** Explainability is not a regulatory checkbox — it's what makes the model useful for non-technical decision-makers.

---

## 6. Survival analysis is underused outside academia

Most student projects use survival analysis for medical or engineering time-to-failure problems. Applying it to customer purchase behaviour — modelling time-to-second-purchase with right-censored observations — is rare in portfolio projects and immediately differentiating. It also provided a key business insight: the 30–90 day intervention window.

**Takeaway:** Statistical techniques from adjacent domains (epidemiology, reliability engineering) often have powerful applications in customer analytics.

---

## 7. The scenario simulation was the most business-relevant output

Notebooks 01–07 are analytical. Notebook 08 makes recommendations. But Notebook 09 — the scenario simulation — is what a CFO or CMO actually needs: "If we invest BRL X, what comes back, when?" Building this forced me to make explicit assumptions (margin rate, retention success rate, budget allocation) that any analyst presenting to leadership must defend. Making assumptions explicit is better than hiding them inside a model.

**Takeaway:** The final deliverable for a decision-science project is a decision, not a model metric.

---

## 8. Data quality was better than expected

Null rates were below 3% across key fields, review coverage was ~95%, and the primary revenue and order data were clean. In real industry projects, this is rarely the case. I should invest more time in imputation strategy documentation and sensitivity analysis — "what if 10% of review scores were missing?" — to demonstrate production-readiness.

**Takeaway:** Document data quality assumptions explicitly. Real projects spend 60% of time on data, not modelling.

---

## 9. The Streamlit Customer Explorer page was the most impactful UX decision

Making individual customer profiles searchable transforms the platform from an aggregate analytics tool into a CRM tool. A campaign manager can type a customer ID from a complaint queue and immediately see their CLV, churn probability, and recommended action. This kind of operationalisation — moving from dashboard to workflow integration — is what separates analytics projects that get used from those that get presented once and forgotten.

**Takeaway:** Think about how the output will be consumed in daily workflows, not just how it will look in a presentation.

---

## 10. What I would do differently

1. **Include a control group analysis** — without A/B test infrastructure, the 25% retention success rate is an assumption. Designing the measurement framework before the campaign, not after, is standard practice.

2. **Add category-level CLV** — understanding which product categories produce the most loyal customers would enable product-team interventions alongside marketing campaigns.

3. **Model the acquisition channel** — knowing whether customers acquired through paid search, organic, or referral have different CLV and churn profiles would change campaign channel mix decisions.

4. **Uncertainty quantification** — reporting CLV as a point estimate without confidence intervals understates model uncertainty. Bootstrapped confidence intervals on CLV predictions would allow risk-adjusted investment decisions.
