"""
Data Cleaner Utilities - Professional data cleaning functions
Author: Data Dashboard Team
Version: 1.0.0
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime
import warnings

warnings.filterwarnings("ignore")


class DataCleaner:
    """Professional data cleaning class with comprehensive methods"""

    def __init__(self, df: pd.DataFrame):
        """
        Initialize DataCleaner with dataframe

        Args:
            df: pandas DataFrame to clean
        """
        self.df = df.copy()
        self.original_df = df.copy()
        self.cleaning_log = []

    def get_quality_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive data quality report

        Returns:
            Dictionary with quality metrics
        """
        report = {
            "basic_info": {
                "rows": self.df.shape[0],
                "columns": self.df.shape[1],
                "memory_usage": f"{self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB",
            },
            "missing_values": {
                "total_missing": int(self.df.isnull().sum().sum()),
                "missing_by_column": self.df.isnull().sum().to_dict(),
                "missing_percentage": (
                    self.df.isnull().sum() / len(self.df) * 100
                ).to_dict(),
                "columns_with_missing": self.df.columns[
                    self.df.isnull().any()
                ].tolist(),
            },
            "duplicates": {
                "total_duplicates": int(self.df.duplicated().sum()),
                "duplicate_percentage": float(
                    self.df.duplicated().sum() / len(self.df) * 100
                ),
            },
            "data_types": {
                "numeric_columns": self.df.select_dtypes(
                    include=[np.number]
                ).columns.tolist(),
                "categorical_columns": self.df.select_dtypes(
                    include=["object"]
                ).columns.tolist(),
                "datetime_columns": self.df.select_dtypes(
                    include=["datetime64"]
                ).columns.tolist(),
                "boolean_columns": self.df.select_dtypes(
                    include=["bool"]
                ).columns.tolist(),
            },
            "outliers": {},
        }

        # Detect outliers using IQR method for numeric columns
        for col in report["data_types"]["numeric_columns"]:
            Q1 = self.df[col].quantile(0.25)
            Q3 = self.df[col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = self.df[
                (self.df[col] < Q1 - 1.5 * IQR) | (self.df[col] > Q3 + 1.5 * IQR)
            ]
            report["outliers"][col] = {
                "count": len(outliers),
                "percentage": float(len(outliers) / len(self.df) * 100),
            }

        return report

    def handle_missing_values(
        self, column: str, method: str, value: Any = None
    ) -> pd.DataFrame:
        """
        Handle missing values in specified column

        Args:
            column: Column name to clean
            method: Method to use ('drop', 'mean', 'median', 'mode', 'constant', 'ffill', 'bfill')
            value: Constant value if method='constant'

        Returns:
            Cleaned DataFrame
        """
        df_clean = self.df.copy()

        if method == "drop":
            df_clean = df_clean.dropna(subset=[column])
            self._log_cleaning(f"Dropped rows with missing values in '{column}'")

        elif method == "mean":
            if pd.api.types.is_numeric_dtype(df_clean[column]):
                mean_val = df_clean[column].mean()
                df_clean[column] = df_clean[column].fillna(mean_val)
                self._log_cleaning(
                    f"Filled missing values in '{column}' with mean: {mean_val:.2f}"
                )
            else:
                raise ValueError(f"Column '{column}' is not numeric")

        elif method == "median":
            if pd.api.types.is_numeric_dtype(df_clean[column]):
                median_val = df_clean[column].median()
                df_clean[column] = df_clean[column].fillna(median_val)
                self._log_cleaning(
                    f"Filled missing values in '{column}' with median: {median_val:.2f}"
                )
            else:
                raise ValueError(f"Column '{column}' is not numeric")

        elif method == "mode":
            mode_val = (
                df_clean[column].mode().iloc[0]
                if not df_clean[column].mode().empty
                else None
            )
            if mode_val is not None:
                df_clean[column] = df_clean[column].fillna(mode_val)
                self._log_cleaning(
                    f"Filled missing values in '{column}' with mode: {mode_val}"
                )
            else:
                raise ValueError(f"No mode found for column '{column}'")

        elif method == "constant":
            if value is not None:
                df_clean[column] = df_clean[column].fillna(value)
                self._log_cleaning(
                    f"Filled missing values in '{column}' with constant: {value}"
                )
            else:
                raise ValueError("Constant value must be provided")

        elif method == "ffill":
            df_clean[column] = df_clean[column].fillna(method="ffill")
            self._log_cleaning(
                f"Filled missing values in '{column}' using forward fill"
            )

        elif method == "bfill":
            df_clean[column] = df_clean[column].fillna(method="bfill")
            self._log_cleaning(
                f"Filled missing values in '{column}' using backward fill"
            )

        self.df = df_clean
        return self.df

    def remove_duplicates(
        self, keep: str = "first", subset: List[str] = None
    ) -> pd.DataFrame:
        """
        Remove duplicate rows

        Args:
            keep: Which duplicates to keep ('first', 'last', False)
            subset: List of columns to consider for duplicates

        Returns:
            Cleaned DataFrame
        """
        before_count = len(self.df)
        self.df = self.df.drop_duplicates(keep=keep, subset=subset)
        after_count = len(self.df)

        self._log_cleaning(
            f"Removed {before_count - after_count} duplicate rows (keep='{keep}')"
        )
        return self.df

    def transform_column(
        self, column: str, transformation: str, **kwargs
    ) -> pd.DataFrame:
        """
        Apply transformation to column

        Args:
            column: Column to transform
            transformation: Type of transformation
            **kwargs: Additional arguments for transformation

        Returns:
            Transformed DataFrame
        """
        df_clean = self.df.copy()

        if transformation == "to_numeric":
            df_clean[column] = pd.to_numeric(df_clean[column], errors="coerce")
            self._log_cleaning(f"Converted '{column}' to numeric")

        elif transformation == "to_string":
            df_clean[column] = df_clean[column].astype(str)
            self._log_cleaning(f"Converted '{column}' to string")

        elif transformation == "to_datetime":
            format_str = kwargs.get("format", None)
            df_clean[column] = pd.to_datetime(
                df_clean[column], format=format_str, errors="coerce"
            )
            self._log_cleaning(f"Converted '{column}' to datetime")

        elif transformation == "to_lower":
            df_clean[column] = df_clean[column].str.lower()
            self._log_cleaning(f"Converted '{column}' to lowercase")

        elif transformation == "to_upper":
            df_clean[column] = df_clean[column].str.upper()
            self._log_cleaning(f"Converted '{column}' to uppercase")

        elif transformation == "strip_whitespace":
            df_clean[column] = df_clean[column].str.strip()
            self._log_cleaning(f"Stripped whitespace from '{column}'")

        elif transformation == "log_transform":
            if pd.api.types.is_numeric_dtype(df_clean[column]):
                df_clean[column] = np.log1p(
                    df_clean[column]
                )  # log(1+x) to handle zeros
                self._log_cleaning(f"Applied log transformation to '{column}'")
            else:
                raise ValueError(f"Column '{column}' is not numeric")

        elif transformation == "standardize":
            if pd.api.types.is_numeric_dtype(df_clean[column]):
                mean = df_clean[column].mean()
                std = df_clean[column].std()
                df_clean[column] = (df_clean[column] - mean) / std
                self._log_cleaning(
                    f"Standardized '{column}' (mean={mean:.2f}, std={std:.2f})"
                )
            else:
                raise ValueError(f"Column '{column}' is not numeric")

        elif transformation == "normalize":
            if pd.api.types.is_numeric_dtype(df_clean[column]):
                min_val = df_clean[column].min()
                max_val = df_clean[column].max()
                df_clean[column] = (df_clean[column] - min_val) / (max_val - min_val)
                self._log_cleaning(f"Normalized '{column}' to [0,1] range")
            else:
                raise ValueError(f"Column '{column}' is not numeric")

        self.df = df_clean
        return self.df

    def remove_outliers(
        self, column: str, method: str = "iqr", threshold: float = 1.5
    ) -> pd.DataFrame:
        """
        Remove outliers from numeric column

        Args:
            column: Column to process
            method: Method ('iqr' or 'zscore')
            threshold: Threshold for outlier detection

        Returns:
            Cleaned DataFrame
        """
        before_count = len(self.df)

        if method == "iqr":
            Q1 = self.df[column].quantile(0.25)
            Q3 = self.df[column].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - threshold * IQR
            upper_bound = Q3 + threshold * IQR
            self.df = self.df[
                (self.df[column] >= lower_bound) & (self.df[column] <= upper_bound)
            ]

        elif method == "zscore":
            from scipy import stats

            z_scores = np.abs(stats.zscore(self.df[column].dropna()))
            self.df = self.df[np.abs(stats.zscore(self.df[column])) <= threshold]

        after_count = len(self.df)
        self._log_cleaning(
            f"Removed {before_count - after_count} outliers from '{column}' using {method.upper()} method"
        )
        return self.df

    def rename_column(self, old_name: str, new_name: str) -> pd.DataFrame:
        """Rename a column"""
        self.df = self.df.rename(columns={old_name: new_name})
        self._log_cleaning(f"Renamed column '{old_name}' to '{new_name}'")
        return self.df

    def drop_column(self, column: str) -> pd.DataFrame:
        """Drop a column"""
        self.df = self.df.drop(columns=[column])
        self._log_cleaning(f"Dropped column '{column}'")
        return self.df

    def create_column(self, name: str, expression: str, **kwargs) -> pd.DataFrame:
        """
        Create a new column based on expression

        Args:
            name: New column name
            expression: Expression to evaluate (e.g., 'col1 + col2')
            **kwargs: Additional parameters

        Returns:
            DataFrame with new column
        """
        try:
            # Safe evaluation of expression
            result = eval(expression, {"df": self.df, "np": np, "pd": pd}, kwargs)
            self.df[name] = result
            self._log_cleaning(
                f"Created new column '{name}' from expression: {expression}"
            )
        except Exception as e:
            raise ValueError(f"Error evaluating expression: {str(e)}")

        return self.df

    def filter_rows(self, condition: str) -> pd.DataFrame:
        """
        Filter rows based on condition

        Args:
            condition: Filter condition (e.g., 'age > 18')

        Returns:
            Filtered DataFrame
        """
        before_count = len(self.df)
        self.df = self.df.query(condition)
        after_count = len(self.df)
        self._log_cleaning(
            f"Filtered rows using condition: '{condition}' (kept {after_count} of {before_count})"
        )
        return self.df

    def reset_to_original(self) -> pd.DataFrame:
        """Reset to original dataframe"""
        self.df = self.original_df.copy()
        self._log_cleaning("Reset to original data")
        return self.df

    def _log_cleaning(self, action: str):
        """Log cleaning action"""
        self.cleaning_log.append(
            {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "action": action,
                "rows_affected": len(self.df),
            }
        )

    def get_cleaning_log(self) -> pd.DataFrame:
        """Get cleaning history as DataFrame"""
        return pd.DataFrame(self.cleaning_log)

    def get_cleaned_data(self) -> pd.DataFrame:
        """Get cleaned DataFrame"""
        return self.df
