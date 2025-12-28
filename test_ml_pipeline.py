"""
Quick test of the ML pipeline without Celery/RabbitMQ
"""
import sys
import os
from pathlib import Path

# Add project root to path
base_path = Path("c:/ML Engineer/automated-ml-retraining")
sys.path.insert(0, str(base_path))

try:
    from app.ml.data import load_data, validate_data
    from app.ml.train import train_model
    from app.ml.evaluate import evaluate_model
    import joblib
    import pandas as pd
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure requirements are installed: pip install -r requirements.txt")
    sys.exit(1)

def run_test():
    print("=" * 60)
    print("  Testing ML Pipeline Locally")
    print("=" * 60)

    # Step 1: Load Data
    print("\n1. Loading data from Kaggle via KaggleHub...")
    try:
        X, y = load_data()
        validate_data(X, y)
        print(f"   [OK] Data loaded: {len(X)} samples, {len(X.columns)} features")
    except Exception as e:
        print(f"   [ERROR] Error loading data: {e}")
        print("\n   Note: This requires Kaggle credentials (kaggle.json) or KAGGLE_USERNAME/KAGGLE_KEY env vars.")
        return

    # Step 2: Train Model
    print("\n2. Training model...")
    try:
        model, X_test, y_test, scaler = train_model()
        print(f"   [OK] Model trained successfully")
    except Exception as e:
        print(f"   [ERROR] Error training model: {e}")
        return

    # Step 3: Evaluate Model
    print("\n3. Evaluating model...")
    try:
        metrics = evaluate_model(model, X_test, y_test)
        print(f"   [OK] Model evaluated")
        print(f"      Accuracy:  {metrics['accuracy']:.4f}")
        print(f"      Precision: {metrics['precision']:.4f}")
        print(f"      Recall:    {metrics['recall']:.4f}")
        print(f"      F1 Score:  {metrics['f1_score']:.4f}")
    except Exception as e:
        print(f"   [ERROR] Error evaluating model: {e}")
        return

    # Step 4: Save Model
    print("\n4. Saving model and metadata...")
    try:
        from app.core.config import MODEL_PATH, METADATA_PATH
        import json
        from datetime import datetime

        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        
        joblib.dump(model, MODEL_PATH)
        
        metadata = {
            "accuracy": metrics["accuracy"],
            "trained_at": datetime.utcnow().isoformat(),
            "status": "local_test_success"
        }
        
        with open(METADATA_PATH, 'w') as f:
            json.dump(metadata, f, indent=2)
            
        print(f"   [OK] Model saved to: {MODEL_PATH}")
        print(f"   [OK] Metadata saved to: {METADATA_PATH}")
    except Exception as e:
        print(f"   [ERROR] Error saving model: {e}")
        return

    print("\n" + "=" * 60)
    print("  [SUCCESS] ML Pipeline Local Test Complete!")
    print("=" * 60)

if __name__ == "__main__":
    run_test()
