# Interview Preparation Guide
## Customer Investment Optimization Platform
### 50+ Questions Across All Technical & Business Domains

---

> **How to use this guide:** For each question, first think through your own answer using the project context. Then read the Strong Answer for framing. The Weak Answer shows what to avoid.

---

## SECTION 1: PROJECT OVERVIEW & BUSINESS FRAMING

**Q1. Walk me through your project.**

*Weak:* "I built a CLV model on Olist data and compared BG/NBD with XGBoost."

*Strong:* "I built a Customer Investment Optimization Platform on real Olist e-commerce transaction data. The core question isn't 'what is each customer's CLV' — it's 'given a limited retention budget, where should we invest it?' Every analytical layer feeds into a business decision: CLV tells us who is worth the most, churn models tell us who is about to leave, revenue-at-risk quantifies the financial exposure, and the decision engine produces a concrete action plan with expected ROI. The Streamlit dashboard makes all of this accessible to a business stakeholder without code."

---

**Q2. What was the most important data engineering decision you made?**

*Weak:* "I cleaned the data and removed nulls."

*Strong:* "The most critical decision was recognising that `customer_id` in Olist is not the true customer identifier. Olist creates a new `customer_id` for every order. If I had used `customer_id` as my customer key, every single customer would appear to have exactly one purchase — making CLV modelling, cohort analysis, and churn prediction impossible. Using `customer_unique_id` was the correct key. This is the kind of domain-specific data gotcha that separates analysts who understand business context from those who just run models."

---

**Q3. Your repeat buyer rate is only 3.1%. Doesn't that make CLV modelling pointless?**

*Weak:* "Yes, the dataset is a limitation."

*Strong:* "No — it makes CLV modelling more important, not less. A 3.1% repeat rate means 97% of customers buy once and never return. The 3% who do return likely generate disproportionate revenue. The BG/NBD model is specifically designed for this non-contractual, low-repeat scenario. And the revenue concentration from Pareto analysis confirms this — a small segment of high-value customers drives a large share of revenue. The whole point of the platform is to identify those customers early, before they churn, and invest in retaining them."

---

**Q4. How is this different from a standard Kaggle project?**

*Weak:* "I used more models and better evaluation metrics."

*Strong:* "In a Kaggle project, the deliverable is a leaderboard score. Here, the deliverable is a business decision. Every model output maps to an action: 'Invest BRL X in this customer because they have BRL Y at risk and a 75% chance of churning.' The churn model isn't evaluated by accuracy — accuracy is meaningless when 97% of customers churn. The CLV model isn't just a regression — it feeds directly into the revenue-at-risk calculation. The scenario simulation doesn't just describe outcomes — it recommends which investment level to pursue based on break-even analysis. That decision-science framing is what separates this from a tutorial project."

---

## SECTION 2: CLV & BG/NBD MODEL

**Q5. What is the BG/NBD model?**

*Strong:* "BG/NBD stands for Beta-Geometric / Negative Binomial Distribution. It's a probabilistic model for non-contractual customer purchase behaviour. It jointly models two processes: (1) how often a customer purchases while active, modelled as a Poisson process with a Gamma-distributed rate across customers, and (2) when a customer 'dies' (becomes permanently inactive), modelled as a Geometric process with Beta-distributed dropout probability. The model outputs the expected number of future transactions and the probability that a customer is still 'alive' given their observed purchase history."

---

**Q6. What is the Gamma-Gamma model and how does it relate to BG/NBD?**

*Strong:* "BG/NBD predicts WHEN customers will purchase. But to get CLV, you also need to know HOW MUCH they'll spend. The Gamma-Gamma model estimates the expected average transaction value for each customer, accounting for the fact that customers vary in their spending and their individual orders also vary. You multiply BG/NBD predicted purchases × Gamma-Gamma expected transaction value = CLV. The Gamma-Gamma model assumes independence between purchase frequency and spend amount — which is a modelling assumption worth acknowledging."

---

**Q7. Why did you use an ensemble of BG/NBD and XGBoost for CLV?**

*Strong:* "Neither model is strictly superior. BG/NBD is theoretically grounded — it was specifically designed for non-contractual purchase behaviour and provides the `prob_alive` metric, which is invaluable for identifying which customers are still active versus permanently lapsed. XGBoost is empirically stronger on holdout revenue prediction because it can capture non-linear feature interactions that BG/NBD's parametric structure misses. By weighting XGBoost 60% and BG/NBD 40%, the ensemble gets the predictive power of ML with the interpretable `prob_alive` signal that BG/NBD uniquely provides."

---

**Q8. How did you validate your CLV model?**

*Strong:* "I used a time-based train/holdout split: calibration period Jan 2017 to May 2018, holdout period Jun–Aug 2018. This is the correct validation approach for CLV — you train on historical behaviour and predict actual future revenue. A random split would allow data leakage (future purchases informing the model that predicts those same future purchases). I evaluated on MAE and RMSE on actual holdout revenue, and reported R² on the log-transformed scale, which is more stable for zero-inflated targets."

---

**Q9. Why use log-transform on CLV targets?**

*Strong:* "Customer revenue is heavily right-skewed and zero-inflated — most customers have zero holdout revenue, and a small fraction have high revenue. Without transformation, ML models minimise MSE on the raw scale and become dominated by the few high-revenue outliers. Log1p transform (log of 1 + revenue) compresses the scale, making the regression task more balanced. Predictions are back-transformed with expm1 for reporting in BRL."

---

## SECTION 3: COHORT ANALYSIS

**Q10. What does cohort analysis tell you that aggregate metrics don't?**

*Strong:* "Aggregate retention rate hides cohort-level variation. Two months with 5% retention can hide the fact that Jan cohort has 8% retention while Jun cohort has 2% — signalling deterioration. Cohort analysis reveals: (1) whether retention is improving or deteriorating over time, (2) which acquisition months produced the most loyal customers, and (3) how long it takes before cohort revenue meaningfully decays. For Olist, cohort analysis confirms that most revenue is captured in month 0 (acquisition month), with rapid decay in subsequent months — the 'leaky bucket' dynamic."

---

**Q11. What is the leaky bucket problem and how does it apply here?**

*Strong:* "The leaky bucket describes a business that acquires customers quickly but loses them nearly as fast. Revenue grows only because new customer acquisition outpaces churn — the moment acquisition slows, revenue falls. Olist shows classic leaky bucket dynamics: 97% of customers don't return, yet revenue is growing because the platform is rapidly acquiring new customers. The risk is that if acquisition costs rise or competition increases, the business can't sustain growth through acquisition alone. The platform's purpose is to identify which customers are worth investing in to reduce the leak rate."

---

## SECTION 4: CHURN MODELLING

**Q12. How did you define churn in a non-contractual marketplace?**

*Strong:* "Unlike subscription businesses, there's no 'cancellation event' in a marketplace. I defined churn as: a customer who does not make a second purchase within 90 days of their first purchase. This is a practical, actionable definition — 90 days is long enough to observe genuine non-return, but short enough to allow timely intervention. For customers with <90 days tenure at the snapshot date, I excluded them from the churn classification to avoid biasing labels."

---

**Q13. Your dataset has 97% churn rate. How did you handle class imbalance?**

*Strong:* "Three approaches: (1) SMOTE oversampling — synthetically increases the minority class (retained customers) in the training set by interpolating between existing samples. Applied only to training data, never test data. (2) `scale_pos_weight` in XGBoost — weights positive class (retained) errors more heavily during training. (3) Evaluation metric selection — reported PR-AUC (Precision-Recall AUC) and F1-score rather than accuracy. Accuracy of 97% would be achieved by a model that predicts 'churned' for every customer — useless. PR-AUC penalises a model for missing the rare retained customers."

---

**Q14. What does SHAP tell you that feature importance doesn't?**

*Strong:* "Traditional feature importance tells you which features the model uses most, averaged across all predictions. SHAP tells you the directional impact of each feature on each individual prediction. For example, feature importance might show 'review_score is important.' SHAP shows 'a review_score of 1 pushes churn probability up by 0.15 for this specific customer, while a review_score of 5 pushes it down by 0.08 for that customer.' SHAP also reveals interaction effects — a high order value combined with a late delivery may have a different churn impact than either alone. This is what makes SHAP actionable for business interventions."

---

**Q15. A marketing manager asks: 'Why does this customer have a 75% churn probability?' How do you explain it?**

*Strong:* "Using SHAP, I can show them: 'This customer received their order 5 days late (delivery_delay_days = +5), which contributes +0.12 to their churn probability. They also gave a review score of 2, contributing +0.18. Their first order value was relatively low (BRL 45), contributing +0.06.' The SHAP waterfall plot makes this readable for a non-technical stakeholder. The business implication is clear: this customer had a bad experience. The appropriate retention action isn't a discount — it's an apology, a service recovery gesture, and a service quality guarantee."

---

## SECTION 5: SURVIVAL ANALYSIS

**Q16. What is survival analysis and why did you use it here?**

*Strong:* "Survival analysis models the time until an event occurs, accounting for censored observations (customers who haven't experienced the event yet). Here, the event is 'making a second purchase.' Customers who never returned are right-censored — we observe them until the snapshot date but don't know if they'll ever return. The Kaplan-Meier estimator gives us the probability that a customer hasn't yet made a second purchase as a function of time since their first purchase. This is more informative than a simple churn rate because it shows the temporal shape of customer attrition — most churn happens in the first 30 days, after which the curve flattens."

---

**Q17. What is right censoring and why does it matter?**

*Strong:* "Right censoring occurs when a customer's observation period ends before the event (second purchase) occurs. In this dataset, customers acquired in August 2018 have only 2 months of observation before the snapshot date. A naive analysis would incorrectly classify them as churned when they simply haven't had enough time to return. Survival analysis handles this correctly: censored customers contribute information about their survival time up to the censoring date but don't bias the estimate of the population survival function. Ignoring censoring would systematically underestimate true retention rates."

---

**Q18. What is the log-rank test?**

*Strong:* "The log-rank test is a non-parametric hypothesis test that compares survival curves across two or more groups. It tests whether the observed event rates differ between groups more than expected by chance. In this project, I used it to test whether high-value customers have a statistically different time-to-second-purchase distribution compared to low-value customers. A p-value < 0.05 means the survival curves are statistically distinguishable — telling us that customer value tier does meaningfully affect return behaviour, which validates using value-tier as a segmentation variable."

---

## SECTION 6: REVENUE-AT-RISK FRAMEWORK

**Q19. How did you calculate Revenue at Risk?**

*Strong:* "Revenue at Risk = Predicted 12-month CLV × Churn Probability. This formula treats churn probability as a weighting factor on expected future revenue. A customer with CLV of BRL 500 and 80% churn probability has BRL 400 at risk. A customer with CLV of BRL 1000 and 20% churn probability has BRL 200 at risk. The first customer should receive more retention investment despite having lower CLV, because their risk-adjusted exposure is higher. This is directly analogous to Expected Loss calculations in credit risk (EL = PD × LGD × EAD)."

---

**Q20. How is this similar to credit risk modelling?**

*Strong:* "The Revenue at Risk framework maps directly to credit risk: Churn Probability ≈ PD (Probability of Default), CLV ≈ EAD (Exposure at Default), and (1 - retention success rate) ≈ LGD (Loss Given Default). The decision to invest in retention is equivalent to a bank deciding whether to restructure a loan at risk of default — you weigh the cost of intervention against the expected value recovered. This framing is particularly relevant for HSBC and Citi, where credit risk and customer analytics teams use similar expected loss calculations."

---

## SECTION 7: DECISION SCIENCE & SCENARIO ANALYSIS

**Q21. What separates an analyst from a decision scientist?**

*Strong:* "An analyst answers 'what happened' and 'what is likely to happen.' A decision scientist answers 'what should we do about it and what will it cost?' In this project: the analyst would say 'churn rate is 97%.' The decision scientist says 'Scenario B (+10% retention) requires BRL X investment, saves BRL Y in revenue, yields Z× ROI, and the break-even retention improvement is W%.' Notebook 09 is the decision scientist's output — it converts uncertainty (churn probability) into financial scenarios and recommends a specific action with quantified upside and cost."

---

**Q22. How did you calculate the break-even retention rate?**

*Strong:* "Break-even is where incremental profit from retained customers equals the cost of the retention programme. I modelled this as: incremental profit = total revenue at risk × retention improvement × gross margin (40%). Investment = % of full recommended budget. Break-even is where these two curves intersect. The curve I plotted in Notebook 09 shows the break-even retention improvement — below this improvement rate, the programme loses money; above it, the programme is profitable. This gives leadership a minimum performance bar for the retention programme."

---

**Q23. Why Scenario B and not Scenario C?**

*Strong:* "Scenario C (+15% retention) is aspirational — achievable but operationally demanding as a first initiative. A 15% improvement requires full personalisation across all segments simultaneously, which is resource-intensive and hard to execute well in the first 6 months. Scenario B (+10%) is ambitious but realistic: it targets the three highest-ROI segments (VIP_AT_RISK, DORMANT_VALUE, LOYAL_CORE), uses well-understood tactics (email campaigns, discount vouchers, proactive outreach), and achieves sufficient ROI to justify the investment. Starting with Scenario B also allows the team to learn and iterate before committing to Scenario C-level spend."

---

## SECTION 8: RANDOM FOREST & XGBOOST

**Q24. What is the difference between Random Forest and XGBoost?**

*Strong:* "Both are ensemble methods but differ in how they combine trees. Random Forest builds trees in parallel (bagging), each on a random subset of data and features, then averages predictions. This reduces variance but not bias. XGBoost builds trees sequentially (boosting) — each tree corrects the errors of the previous one using gradient descent on the loss function. This reduces both bias and variance but is more prone to overfitting if not regularised. In practice, XGBoost usually outperforms Random Forest on structured tabular data with hyperparameter tuning, which is why it won in both the CLV and churn notebooks."

---

**Q25. What is `scale_pos_weight` in XGBoost and why did you use it?**

*Strong:* "`scale_pos_weight` tells XGBoost how much more to weight errors on the positive class (retained customers = minority class). Setting it to the ratio of negative/positive samples in the training set compensates for class imbalance without artificially changing the training data distribution (unlike SMOTE). It effectively increases the cost of missing a true retained customer in the loss function. I used it in addition to SMOTE for belt-and-suspenders imbalance handling."

---

**Q26. How do you prevent XGBoost from overfitting?**

*Strong:* "Multiple regularisation strategies: (1) `max_depth=5` limits tree depth, preventing memorisation of training examples. (2) `subsample=0.8` uses 80% of training rows per tree — introduces randomness and reduces variance. (3) `colsample_bytree=0.8` uses 80% of features per tree — similar to Random Forest's feature randomisation. (4) `reg_alpha=0.1` and `reg_lambda=1.0` add L1 and L2 penalties on leaf weights. (5) `learning_rate=0.05` with `n_estimators=500` — slow learning with many trees. Validation on a held-out test set confirms generalisation."

---

## SECTION 9: COMPANY-SPECIFIC QUESTIONS

**Q27. [HSBC] How would this project apply in a banking context?**

*Strong:* "The framework maps directly to retail banking customer analytics. Replace 'marketplace orders' with 'product holdings' (current account, credit card, mortgage, savings). CLV becomes customer profitability — expected net interest income + fee revenue over the relationship. Churn becomes product attrition — will this customer close their credit card or move their mortgage to a competitor? Revenue at Risk becomes income at risk from product closure. The decision engine becomes: which customers should receive a relationship manager call, a product upgrade offer, or a rate retention negotiation? The methodology is identical; the business domain changes."

---

**Q28. [HSBC Campaign Analytics] How would you use this to design a campaign?**

*Strong:* "The VIP_AT_RISK segment with churn probability > 65% and CLV in the top quartile is the primary campaign target. I'd design a multi-touch campaign: Touch 1 (Day 7 post-last-purchase) — personalised email with product recommendations based on their category history. Touch 2 (Day 21) — exclusive loyalty offer (10% discount, free shipping). Touch 3 (Day 45) — customer success call for highest-value VIP_AT_RISK customers. The decision engine provides the recommended investment per customer (15% of CLV), so the campaign budget is self-calibrating. A/B testing: 50% of VIP_AT_RISK receive the campaign, 50% are control. Measure 90-day repurchase rate delta."

---

**Q29. [American Express] How does this relate to AmEx's customer analytics approach?**

*Strong:* "AmEx is known for premium customer relationship management — they have a much higher CLV per cardholder than mass-market card issuers because they invest heavily in retaining high spenders. This project mirrors that philosophy exactly: don't waste retention budget on low-CLV customers; concentrate it on the customers who drive disproportionate revenue. The VIP_AT_RISK segment here is analogous to AmEx's Platinum and Centurion cardholders — the segment where personalised service, proactive outreach, and exclusive benefits generate the highest retention ROI. The survival analysis also provides the 'intervention window' — AmEx's concierge service is most effective if deployed before a cardholder has disengaged, not after."

---

**Q30. [Citi Analytics] How would you present this to a senior stakeholder?**

*Strong:* "I'd use the Executive Dashboard as the entry point: three headline numbers — total revenue at risk (the burning platform), VIP customers at risk (the priority), recommended investment for Scenario B (the ask). Then I'd walk through the decision matrix — four quadrants of CLV vs churn risk — and show where to concentrate budget. I'd close with the scenario simulation: 'If we achieve 10% retention improvement on our highest-value segments, we recover BRL X at a cost of BRL Y, yielding Z× ROI.' The Streamlit dashboard lets the stakeholder interact with the customer explorer directly — they can search any customer ID and see their profile, which makes the analysis tangible and credible."

---

## SECTION 10: STATISTICAL FOUNDATIONS

**Q31. What is the difference between MAE and RMSE?**

*Strong:* "MAE (Mean Absolute Error) treats all errors equally — a BRL 100 error and a BRL 10 error contribute proportionally to the average. RMSE squares errors before averaging, meaning large errors are penalised disproportionately more. For CLV prediction where occasional large-value customer mispredictions matter more than many small errors, RMSE is the appropriate primary metric. I report both because MAE gives business stakeholders a more intuitive sense of 'average prediction error in BRL,' while RMSE is the model selection criterion."

---

**Q32. What is the difference between precision and recall?**

*Strong:* "In the churn context: Precision = of the customers we flag as churned, what fraction actually churned? Recall = of all customers who actually churned, what fraction did we catch? High precision with low recall means we're conservative — we flag few customers but those we flag are true churners. High recall with low precision means we're liberal — we flag most churners but also flag many customers who wouldn't have churned anyway. The business cost function determines the optimal trade-off: if retention campaigns are cheap, prefer high recall. If campaigns are expensive or intrusive, prefer high precision."

---

**Q33. What is AUC-ROC vs AUC-PR?**

*Strong:* "ROC-AUC measures the model's ability to rank positive examples above negative examples, averaged across all thresholds. It is threshold-agnostic and useful for balanced class problems. PR-AUC (Precision-Recall AUC) focuses specifically on the model's performance on the minority class, measuring how well it balances precision and recall for positives. With 97% negative class (churned), a model that predicts 'churned' for everything gets ROC-AUC = 0.5 — worse than random on the correct metric. PR-AUC correctly penalises this behaviour. For severe class imbalance, PR-AUC is always the more informative metric."

---

**Q34. What is P(alive) in the BG/NBD model?**

*Strong:* "P(alive) is the posterior probability that a customer is still in the 'active' state and has not permanently dropped out. In BG/NBD, each customer can be in one of two latent states: active (still making purchases at their individual rate) or dead (permanently inactive). P(alive) is estimated from the customer's purchase history — a customer with recent purchases and consistent frequency has high P(alive); a customer with no purchases for 18 months after previously buying monthly has low P(alive). This is directly useful for business decisions: customers with high CLV but low P(alive) are candidates for win-back campaigns."

---

**Q35. Explain k-fold cross-validation and when you'd use it.**

*Strong:* "K-fold CV splits the data into k equal folds, trains on k-1 folds, and tests on the remaining fold, rotating k times and averaging metrics. It's appropriate when data is limited and you want a more stable estimate of generalisation error than a single train/test split. However, for time-series data (like CLV prediction), standard k-fold is inappropriate because it allows future data to 'leak' into training. For this project I used a time-based split (calibration + holdout windows) instead, which correctly respects temporal order. I'd use k-fold for the churn classifier where temporal ordering is less critical."

---

## SECTION 11: STREAMLIT & DEPLOYMENT

**Q36. Why Streamlit over a Jupyter notebook for the dashboard?**

*Strong:* "Jupyter notebooks are excellent for analysis but not for business users. A marketing manager cannot open a Jupyter notebook, run cells in order, and interpret outputs — they need a click-and-explore interface. Streamlit converts Python analysis into a web app with minimal boilerplate, supports interactivity (search, filters, sliders), and can be deployed on Streamlit Community Cloud with a single command. The Customer Explorer page — where you can search any customer_unique_id and see their full profile, CLV, churn probability, and recommended action — would be impossible in a notebook but is natural in Streamlit."

---

**Q37. How would you scale this system to a production environment?**

*Strong:* "The analytical architecture I built is production-ready in structure, even if not in infrastructure. In a real deployment: (1) The data pipeline would move to an orchestration tool like Airflow, with daily updates from the transactional database. (2) Model training would run on a scheduled cadence (weekly or monthly) to account for distribution drift. (3) The BG/NBD and XGBoost models would be serialised with MLflow for versioning. (4) The Streamlit app would move to an internal BI tool (Tableau, Looker, or PowerBI) or remain as a containerised internal app. (5) The customer_action_plan.csv would feed directly into CRM systems (Salesforce, HubSpot) via API integration for automated campaign triggering. As a B.Tech student, I've prioritised the analytical rigour over infrastructure — the decisions this system makes are correct even if the delivery mechanism would change in enterprise."

---

## SECTION 12: PROCESS & JUDGEMENT QUESTIONS

**Q38. What was the hardest problem you solved in this project?**

*Strong:* "The hardest challenge was churn definition. In subscription businesses, churn is an observable event. In a non-contractual marketplace, it doesn't exist — it's an abstraction. I had to decide: what does 'churned' mean for Olist? I landed on 'no second purchase within 90 days of first purchase' after considering the survival analysis results, which showed that most customers who return do so within 60–90 days. Choosing a shorter window (30 days) would over-label customers as churned who simply have longer purchase cycles. Choosing a longer window (180 days) would delay the model's ability to take timely action. 90 days was the business-grounded choice."

---

**Q39. What would you do differently if you had more time?**

*Strong:* "Three things: (1) Feature engineering at the category level — understanding which product categories have the highest repeat rates would enable category-specific retention strategies. (2) A more sophisticated churn model with temporal features — using the sequence of purchase events, not just static aggregates. A recurrent neural network or a transformer-based sequence model could capture the 'story' of a customer's engagement arc. (3) A/B test simulation — instead of assuming a 25% retention success rate in the scenario analysis, I would model it as a range with confidence intervals, giving leadership a risk-adjusted rather than point-estimate ROI."

---

**Q40. How would you explain the BG/NBD model to a non-technical stakeholder?**

*Strong:* "Imagine each customer has a hidden coin they flip every time they consider buying again. If it comes up heads, they buy. If it comes up tails, they buy less often. But there's also a second, rarer coin — if this one comes up tails, the customer 'drops out' permanently and will never buy again. The BG/NBD model estimates both coins — how often a customer buys while active, and how likely they are to have dropped out based on how long they've been quiet. 'P(alive)' is the probability that the customer hasn't flipped the dropout coin yet. Customers with high P(alive) who haven't bought recently are the highest-priority re-engagement targets — they're still there, they just need a nudge."

---

## SECTION 13: FINAL RAPID-FIRE QUESTIONS

**Q41. What is multicollinearity and is it a problem for XGBoost?**
*Strong:* "Multicollinearity is when input features are highly correlated. It's a major problem for linear models (inflates coefficient uncertainty) but not for tree-based models like XGBoost. Trees split on one feature at a time and don't estimate linear coefficients, so collinearity doesn't affect prediction quality — only SHAP interpretation can be misleading (importance may shift between correlated features)."

**Q42. What is regularisation and why does it matter?**
*Strong:* "Regularisation adds a penalty to the loss function for model complexity. L1 (Lasso) penalises sum of absolute weights — can zero out features (feature selection). L2 (Ridge) penalises sum of squared weights — shrinks all weights toward zero without zeroing. XGBoost supports both via reg_alpha (L1) and reg_lambda (L2). Prevents overfitting by discouraging the model from fitting noise in training data."

**Q43. What is the curse of dimensionality?**
*Strong:* "In high-dimensional spaces, data becomes sparse — every point is far from every other point. Distance-based models (KNN, Gaussian processes) degrade badly. Tree-based models (RF, XGBoost) are relatively robust because they make axis-aligned splits and don't rely on distance. My feature matrix has ~40 features, well within the range where this is not a practical issue."

**Q44. What is data leakage?**
*Strong:* "Using information in training that wouldn't be available at prediction time. In CLV validation, using holdout-period data in the calibration features would be leakage. In churn modelling, using total order count (which includes future orders) would be leakage — I only used features derivable from the first order. Leakage causes over-optimistic training metrics that don't generalise."

**Q45. What is Shapley value?**
*Strong:* "Shapley values come from cooperative game theory. They answer: how much does each player (feature) contribute to the outcome (prediction), given all possible orderings of players entering the game? SHAP (SHapley Additive exPlanations) computes an efficient approximation for tree models. Every prediction can be decomposed as base_value + sum(SHAP values per feature), where SHAP values sum to the prediction deviation from the base value."

**Q46. What would you do if your model's PR-AUC was 0.05?**
*Strong:* "A PR-AUC of 0.05 is close to the baseline (prevalence ≈ 0.03 in our case, so baseline PR-AUC ≈ 0.03). I'd investigate: (1) Feature quality — are the features informative for the target? (2) Label quality — is the churn definition correct? (3) Class imbalance handling — did SMOTE run correctly? (4) Temporal leakage — am I predicting events that have already happened? (5) Sample size — do I have enough positive examples to learn from?"

**Q47. What is the difference between bagging and boosting?**
*Strong:* "Bagging (Bootstrap Aggregating) builds models in parallel on random subsets of data and aggregates predictions (averaging or voting). Reduces variance. Random Forest is the canonical bagging method. Boosting builds models sequentially, each correcting the errors of the previous one. Reduces bias and variance. XGBoost/LightGBM/AdaBoost are boosting methods. Boosting typically outperforms bagging on structured data; bagging is more robust to outliers and easier to parallelise."

**Q48. Why didn't you use deep learning?**
*Strong:* "Three reasons: (1) Scale — 96,000 customers is small for deep learning. Gradient boosting models typically outperform neural networks on tabular data at this scale. (2) Interpretability — HSBC, Citi, and AmEx operate in regulated environments where model decisions may need to be explained to regulators. XGBoost + SHAP provides this; a deep neural network does not. (3) Complexity — adding a neural network would have added months of development, tuning, and explanation overhead with likely marginal performance gain on this dataset."

**Q49. What metrics would you track post-deployment?**
*Strong:* "Population-level: monthly retention rate by segment, revenue per retained customer, campaign conversion rate. Model-level: PSI (Population Stability Index) to detect distribution drift in feature inputs, churn score calibration (do 70% probability customers actually churn 70% of the time?), holdout revenue vs CLV prediction accuracy on a rolling 3-month basis. Business-level: ROI per segment, incremental revenue from Scenario B campaign, cost per retained customer. I'd set alert thresholds and auto-retrain triggers if PSI exceeds 0.2."

**Q50. Biggest lesson from this project?**
*Strong:* "That the business question must precede the model choice. I could have started with 'let me train a churn model' — but that would have given me a classifier with no business context. Starting instead with 'how should a company allocate limited retention budget?' forced every technical decision to serve a business purpose: the churn model exists to feed the revenue-at-risk calculation, which feeds the decision engine, which feeds the ROI simulation. The analytical rigour is identical, but the framing makes it immediately useful to a business stakeholder and immediately legible to a hiring manager in analytics."

---

*Prepare concrete numbers from your actual model outputs when answering questions that reference specific metrics.*
