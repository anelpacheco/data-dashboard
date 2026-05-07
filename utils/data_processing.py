# Reemplaza el contenido de utils/data_processing.py con este código completo
"""
Data processing utilities for CSV loading and validation
"""

import pandas as pd
import numpy as np
from typing import Tuple, Optional, Dict, Any
import hashlib
from datetime import datetime


def load_csv_file(uploaded_file) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    Load CSV file into pandas DataFrame with error handling

    Args:
        uploaded_file: Streamlit uploaded file object

    Returns:
        Tuple of (DataFrame, error_message)
    """
    if uploaded_file is None:
        return None, "No file uploaded"

    try:
        # Try different encodings
        encodings = ["utf-8", "latin1", "iso-8859-1", "cp1252"]

        for encoding in encodings:
            try:
                df = pd.read_csv(uploaded_file, encoding=encoding)

                # Basic validation
                if df.empty:
                    return None, "CSV file is empty"

                if len(df.columns) == 1:
                    # Might be using wrong delimiter
                    df = pd.read_csv(uploaded_file, encoding=encoding, sep=";")

                # Clean column names
                df.columns = df.columns.str.strip().str.replace(" ", "_").str.lower()

                # Add metadata
                df.attrs["upload_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                df.attrs["file_name"] = uploaded_file.name
                df.attrs["rows"] = len(df)
                df.attrs["columns"] = len(df.columns)

                return df, None

            except UnicodeDecodeError:
                continue
            except Exception as e:
                continue

        return (
            None,
            f"Could not read CSV with common encodings. Please check file format.",
        )

    except Exception as e:
        return None, f"Error loading file: {str(e)}"


def load_excel_file(uploaded_file) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    Load Excel file into pandas DataFrame

    Args:
        uploaded_file: Streamlit uploaded file object

    Returns:
        Tuple of (DataFrame, error_message)
    """
    try:
        df = pd.read_excel(uploaded_file, engine="openpyxl")

        if df.empty:
            return None, "Excel file is empty"

        # Clean column names
        df.columns = df.columns.str.strip().str.replace(" ", "_").str.lower()

        df.attrs["upload_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        df.attrs["file_name"] = uploaded_file.name

        return df, None

    except Exception as e:
        return None, f"Error loading Excel file: {str(e)}"


def get_data_info(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Get comprehensive data information

    Args:
        df: pandas DataFrame

    Returns:
        Dictionary with data information
    """
    if df is None or df.empty:
        return {}

    info = {
        "shape": {"rows": df.shape[0], "columns": df.shape[1]},
        "columns": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "missing_percentage": (df.isnull().sum() / len(df) * 100).round(2).to_dict(),
        "memory_usage": f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB",
        "duplicates": df.duplicated().sum(),
        "numeric_columns": df.select_dtypes(include=[np.number]).columns.tolist(),
        "categorical_columns": df.select_dtypes(include=["object"]).columns.tolist(),
    }

    # Add basic statistics for numeric columns
    if info["numeric_columns"]:
        info["basic_stats"] = df[info["numeric_columns"]].describe().to_dict()

    return info


def get_data_preview(df: pd.DataFrame, n_rows: int = 10) -> pd.DataFrame:
    """
    Get first n rows of dataframe

    Args:
        df: pandas DataFrame
        n_rows: number of rows to preview

    Returns:
        DataFrame preview
    """
    if df is None or df.empty:
        return pd.DataFrame()

    return df.head(n_rows)


def get_data_sample(df: pd.DataFrame, n_rows: int = 5) -> pd.DataFrame:
    """
    Get random sample of dataframe

    Args:
        df: pandas DataFrame
        n_rows: number of rows to sample

    Returns:
        DataFrame sample
    """
    if df is None or df.empty:
        return pd.DataFrame()

    sample_size = min(n_rows, len(df))
    return df.sample(n=sample_size, random_state=42)


def validate_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Validate data quality and return quality metrics

    Args:
        df: pandas DataFrame

    Returns:
        Dictionary with data quality metrics
    """
    if df is None or df.empty:
        return {}

    quality_metrics = {"completeness": {}, "uniqueness": {}, "validity": {}}

    # Completeness (non-null percentage)
    for col in df.columns:
        completeness = (1 - df[col].isnull().sum() / len(df)) * 100
        quality_metrics["completeness"][col] = round(completeness, 2)

    # Uniqueness (unique values percentage)
    for col in df.columns:
        uniqueness = (df[col].nunique() / len(df)) * 100
        quality_metrics["uniqueness"][col] = round(uniqueness, 2)

    # Validity (type consistency)
    for col in df.columns:
        expected_type = df[col].dtype
        actual_type = df[col].dtype
        quality_metrics["validity"][col] = expected_type == actual_type

    return quality_metrics


def generate_file_hash(uploaded_file) -> str:
    """
    Generate unique hash for uploaded file

    Args:
        uploaded_file: Streamlit uploaded file object

    Returns:
        Hash string
    """
    if uploaded_file is None:
        return ""

    content = uploaded_file.getvalue()
    return hashlib.md5(content).hexdigest()
