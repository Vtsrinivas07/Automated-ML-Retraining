from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.linear_model import LogisticRegression
import pandas as pd
from typing import Dict

def evaluate_model(model: LogisticRegression, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, float]:
    """
    Evaluate model performance with multiple metrics.
    
    Args:
        model: Trained model
        X_test: Test features
        y_test: Test target
        
    Returns:
        Dictionary with performance metrics
    """
    predictions = model.predict(X_test)
    
    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "precision": float(precision_score(y_test, predictions, average='weighted', zero_division=0)),
        "recall": float(recall_score(y_test, predictions, average='weighted', zero_division=0)),
        "f1_score": float(f1_score(y_test, predictions, average='weighted', zero_division=0))
    }
    
    # Add confusion matrix
    cm = confusion_matrix(y_test, predictions)
    metrics["confusion_matrix"] = cm.tolist()
    
    return metrics

def check_model_quality(metrics: Dict[str, float], threshold: float = 0.85) -> bool:
    """
    Check if model meets quality threshold.
    
    Args:
        metrics: Model performance metrics
        threshold: Minimum acceptable accuracy
        
    Returns:
        True if model meets quality standards
    """
    return metrics["accuracy"] >= threshold
