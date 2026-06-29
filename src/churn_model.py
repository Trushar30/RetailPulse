"""
churn_model.py - Customer churn prediction using XGBoost.

Churn prediction is essentially: "which customers are likely to stop 
buying from us?" I used XGBoost because it handles mixed feature types 
well and SHAP integration is straightforward.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.metrics import (
    classification_report, roc_auc_score, precision_recall_curve,
    confusion_matrix, f1_score, accuracy_score
)
from sklearn.preprocessing import LabelEncoder
import joblib
import os


def define_churn(customer_features, recency_threshold=90):
    """
    Defines churn label based on recency.
    
    If a customer hasn't purchased in over 90 days, we consider them churned.
    This threshold is debatable — some businesses use 60 or 120 days.
    I went with 90 because it's a common retail benchmark.
    
    Parameters:
        customer_features: DataFrame with customer data and 'recency' column
        recency_threshold: Days of inactivity before a customer is labeled as churned
    
    Returns:
        DataFrame with 'churned' column added
    """
    df = customer_features.copy()
    
    # primary churn definition — based on recency
    df['churned'] = (df['recency'] > recency_threshold).astype(int)
    
    # also consider very low frequency customers
    if 'frequency' in df.columns:
        low_freq = df['frequency'] <= 1
        high_recency = df['recency'] > recency_threshold * 0.7
        df.loc[low_freq & high_recency, 'churned'] = 1
    
    churn_rate = df['churned'].mean()
    print(f"  Churn rate: {churn_rate:.1%}")
    print(f"  Churned: {df['churned'].sum()}, Active: {(1 - df['churned']).sum()}")
    
    return df


def prepare_churn_features(df):
    """
    Prepares features for the churn model.
    
    Selects relevant columns, handles encoding, and splits into X/y.
    I removed customer_id and date columns since they're not predictive.
    """
    # columns to exclude from features
    exclude_cols = [
        'customer_id', 'signup_date', 'churned', 'segment',
        'R_score', 'F_score', 'M_score', 'rfm_score'
    ]
    
    # keep only numeric and boolean columns
    feature_cols = [
        col for col in df.columns 
        if col not in exclude_cols and df[col].dtype in ['int64', 'float64', 'bool']
    ]
    
    X = df[feature_cols].copy()
    y = df['churned'].copy()
    
    # handle any remaining NaN values
    X = X.fillna(X.median())
    
    # convert boolean to int
    for col in X.select_dtypes(include=['bool']).columns:
        X[col] = X[col].astype(int)
    
    print(f"  Features selected: {len(feature_cols)}")
    print(f"  Feature names: {feature_cols}")
    
    return X, y, feature_cols


def train_xgboost(X_train, y_train, params=None):
    """
    Trains an XGBoost classifier for churn prediction.
    
    Default parameters are tuned based on what worked for our dataset.
    The scale_pos_weight helps handle class imbalance.
    """
    import xgboost as xgb
    
    if params is None:
        # calculate class weight for imbalanced data
        n_pos = y_train.sum()
        n_neg = len(y_train) - n_pos
        scale_weight = n_neg / max(n_pos, 1)
        
        params = {
            'n_estimators': 200,
            'max_depth': 6,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'scale_pos_weight': scale_weight,
            'random_state': 42,
            'eval_metric': 'auc',
            'use_label_encoder': False,
        }
    
    model = xgb.XGBClassifier(**params)
    model.fit(
        X_train, y_train,
        verbose=False,
    )
    
    print("  XGBoost model trained")
    return model


def tune_with_optuna(X, y, n_trials=30):
    """
    Hyperparameter tuning with Optuna.
    
    Optuna uses Bayesian optimization which is smarter than grid search.
    30 trials is enough to find good parameters for our dataset size.
    """
    import optuna
    import xgboost as xgb
    
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    
    def objective(trial):
        params = {
            'n_estimators': trial.suggest_int('n_estimators', 100, 500),
            'max_depth': trial.suggest_int('max_depth', 3, 10),
            'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
            'subsample': trial.suggest_float('subsample', 0.6, 1.0),
            'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
            'min_child_weight': trial.suggest_int('min_child_weight', 1, 10),
            'gamma': trial.suggest_float('gamma', 0, 5),
            'random_state': 42,
            'eval_metric': 'auc',
            'use_label_encoder': False,
        }
        
        # 3-fold CV for speed
        cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
        scores = []
        
        for train_idx, val_idx in cv.split(X, y):
            X_tr, X_val = X.iloc[train_idx], X.iloc[val_idx]
            y_tr, y_val = y.iloc[train_idx], y.iloc[val_idx]
            
            model = xgb.XGBClassifier(**params)
            model.fit(X_tr, y_tr, verbose=False)
            
            y_pred_proba = model.predict_proba(X_val)[:, 1]
            scores.append(roc_auc_score(y_val, y_pred_proba))
        
        return np.mean(scores)
    
    study = optuna.create_study(direction='maximize')
    study.optimize(objective, n_trials=n_trials, show_progress_bar=True)
    
    print(f"\n  Best AUC-ROC: {study.best_value:.4f}")
    print(f"  Best params: {study.best_params}")
    
    return study.best_params


def evaluate_model(model, X_test, y_test):
    """
    Comprehensive model evaluation — generates all the metrics we need.
    """
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    metrics = {
        'accuracy': accuracy_score(y_test, y_pred),
        'auc_roc': roc_auc_score(y_test, y_pred_proba),
        'f1': f1_score(y_test, y_pred),
    }
    
    print("\n  Model Evaluation:")
    print(f"    Accuracy:  {metrics['accuracy']:.4f}")
    print(f"    AUC-ROC:   {metrics['auc_roc']:.4f}")
    print(f"    F1 Score:  {metrics['f1']:.4f}")
    print(f"\n  Classification Report:")
    print(classification_report(y_test, y_pred, target_names=['Active', 'Churned']))
    
    return metrics, y_pred, y_pred_proba


def get_shap_values(model, X):
    """
    Computes SHAP values for model explainability.
    
    SHAP is great because it tells us WHY the model makes each prediction,
    not just what the prediction is. This is important for business users.
    """
    import shap
    
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X)
    
    return explainer, shap_values


def save_model(model, filepath='models/churn_model.joblib'):
    """Saves the trained model to disk."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    joblib.dump(model, filepath)
    print(f"  Model saved: {filepath}")


def load_model(filepath='models/churn_model.joblib'):
    """Loads a saved model from disk."""
    model = joblib.load(filepath)
    print(f"  Model loaded: {filepath}")
    return model
