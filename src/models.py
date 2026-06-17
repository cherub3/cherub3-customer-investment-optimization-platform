"""
Model wrappers and evaluation utilities.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import (
    mean_absolute_error, mean_squared_error, r2_score,
    roc_auc_score, average_precision_score, f1_score,
    classification_report
)


def regression_metrics(y_true, y_pred, label: str = '') -> dict:
    """Return MAE, RMSE, R² for regression output."""
    mae  = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2   = r2_score(y_true, y_pred)
    result = {'MAE': mae, 'RMSE': rmse, 'R2': r2}
    if label:
        print(f'{label}: MAE={mae:.2f}  RMSE={rmse:.2f}  R²={r2:.4f}')
    return result


def classification_metrics(y_true, y_prob, threshold: float = 0.5, label: str = '') -> dict:
    """Return ROC-AUC, PR-AUC, F1 for binary classification."""
    y_pred = (y_prob >= threshold).astype(int)
    roc    = roc_auc_score(y_true, y_prob)
    pr     = average_precision_score(y_true, y_prob)
    f1     = f1_score(y_true, y_pred)
    result = {'ROC_AUC': roc, 'PR_AUC': pr, 'F1': f1}
    if label:
        print(f'{label}: ROC-AUC={roc:.4f}  PR-AUC={pr:.4f}  F1={f1:.4f}')
    return result


def revenue_at_risk(clv: pd.Series, churn_prob: pd.Series) -> pd.Series:
    """Element-wise Revenue at Risk = CLV × Churn Probability."""
    return clv * churn_prob


def scenario_revenue_saved(rar: pd.Series, retention_improvement: float) -> float:
    """Total revenue saved if churn reduces by retention_improvement fraction."""
    return float((rar * retention_improvement).sum())
