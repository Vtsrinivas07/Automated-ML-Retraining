from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from typing import Tuple
import pandas as pd
import numpy as np
from app.ml.data import load_data, validate_data

def train_model() -> Tuple[LogisticRegression, pd.DataFrame, pd.Series, StandardScaler]:
    """
    Train a logistic regression model on the dataset.
    
    Returns:
        Tuple of (trained_model, X_test, y_test, scaler)
    """
    # Load and validate data
    X, y = load_data()
    validate_data(X, y)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train model
    model = LogisticRegression(
        max_iter=1000,
        random_state=42,
        solver='lbfgs',
        class_weight='balanced'
    )
    model.fit(X_train_scaled, y_train)
    
    # Convert back to DataFrame for consistency
    X_test_scaled_df = pd.DataFrame(
        X_test_scaled, 
        columns=X_test.columns, 
        index=X_test.index
    )
    
    return model, X_test_scaled_df, y_test, scaler

def get_model_info(model: LogisticRegression) -> dict:
    """
    Extract model information for logging.
    
    Args:
        model: Trained model
        
    Returns:
        Dictionary with model metadata
    """
    return {
        "model_type": type(model).__name__,
        "n_features": model.n_features_in_,
        "classes": model.classes_.tolist(),
        "coefficients_shape": model.coef_.shape
    }
