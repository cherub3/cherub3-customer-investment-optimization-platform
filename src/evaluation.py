"""
Model evaluation utilities — comparison tables and validation helpers.
"""
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def compare_regressors(models: dict, X_test, y_test_log, log_transform: bool = True) -> pd.DataFrame:
    """
    Compare multiple regression models on the same test set.

    models: dict of {name: fitted_model}
    y_test_log: log-transformed target
    Returns a DataFrame with MAE, RMSE, R2 per model.
    """
    rows = []
    y_actual = np.expm1(y_test_log) if log_transform else y_test_log

    for name, model in models.items():
        y_pred_log = model.predict(X_test)
        y_pred     = np.expm1(y_pred_log).clip(min=0) if log_transform else y_pred_log
        rows.append({
            'Model': name,
            'MAE (BRL)':    mean_absolute_error(y_actual, y_pred),
            'RMSE (BRL)':   np.sqrt(mean_squared_error(y_actual, y_pred)),
            'R² (log)':     r2_score(y_test_log, y_pred_log),
        })

    return pd.DataFrame(rows).sort_values('RMSE (BRL)')


def holdout_validation_summary(actual: pd.Series, predicted: pd.Series) -> dict:
    """Quick holdout summary for time-series validation."""
    pct_non_zero = (actual > 0).mean()
    return {
        'total_actual':          actual.sum(),
        'total_predicted':       predicted.sum(),
        'bias_pct':              (predicted.sum() - actual.sum()) / max(actual.sum(), 1) * 100,
        'pct_customers_bought':  pct_non_zero,
        'mae':                   mean_absolute_error(actual, predicted),
        'rmse':                  np.sqrt(mean_squared_error(actual, predicted)),
    }
