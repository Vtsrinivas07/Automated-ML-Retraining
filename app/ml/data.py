import pandas as pd
import kagglehub
from pathlib import Path
from typing import Tuple
import logging

logger = logging.getLogger(__name__)

def load_data() -> Tuple[pd.DataFrame, pd.Series]:
    """
    Load training data from Kaggle using kagglehub.
    
    Downloads the UCI Heart Disease dataset directly from Kaggle.
    No manual dataset management required.
    
    Returns:
        Tuple of (features, target)
    """
    try:
        logger.info("Downloading dataset from Kaggle using kagglehub...")
        
        # Download dataset from Kaggle (cached after first download)
        dataset_path = kagglehub.dataset_download("johnsmith88/heart-disease-dataset")
        
        logger.info(f"Dataset downloaded to: {dataset_path}")
        
        # Find the CSV file in the downloaded dataset
        dataset_dir = Path(dataset_path)
        csv_files = list(dataset_dir.glob("*.csv"))
        
        if not csv_files:
            raise FileNotFoundError(f"No CSV files found in {dataset_path}")
        
        # Use the first CSV file (typically heart.csv)
        csv_file = csv_files[0]
        logger.info(f"Loading data from: {csv_file}")
        
        df = pd.read_csv(csv_file)
        
        if "target" not in df.columns:
            raise ValueError("Dataset must contain 'target' column")
        
        X = df.drop("target", axis=1)
        y = df["target"]
        
        logger.info(f"Data loaded successfully: {len(df)} samples, {len(X.columns)} features")
        
        return X, y
        
    except Exception as e:
        logger.error(f"Error loading data from Kaggle: {e}")
        raise

def validate_data(X: pd.DataFrame, y: pd.Series) -> bool:
    """
    Validate that data is suitable for training.
    
    Args:
        X: Feature dataframe
        y: Target series
        
    Returns:
        True if data is valid
    """
    if len(X) == 0:
        raise ValueError("Dataset is empty")
    
    if len(X) != len(y):
        raise ValueError("Features and target have different lengths")
    
    if X.isnull().any().any():
        logger.warning("Dataset contains null values, will be handled during preprocessing")
    
    logger.info(f"Data validation passed: {len(X)} samples")
    
    return True
