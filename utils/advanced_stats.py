"""
Advanced Statistics Utilities - Hypothesis testing, regression, and statistical analysis
Author: Data Dashboard Team
Version: 1.0.0
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from scipy import stats
from scipy.stats import ttest_ind, f_oneway, pearsonr, spearmanr, chi2_contingency
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import r2_score, mean_squared_error
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings

warnings.filterwarnings("ignore")


class AdvancedStatistics:
    """Advanced statistical analysis class"""

    def __init__(self, df: pd.DataFrame):
        """
        Initialize AdvancedStatistics with dataframe

        Args:
            df: pandas DataFrame for analysis
        """
        self.df = df
        self.numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_cols = df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()

    def perform_ttest(
        self, group_col: str, value_col: str, group1: Any, group2: Any
    ) -> Dict[str, Any]:
        """
        Perform independent t-test between two groups

        Args:
            group_col: Column containing group labels
            value_col: Numeric column to compare
            group1: First group value
            group2: Second group value

        Returns:
            Dictionary with test results
        """
        if value_col not in self.numeric_cols:
            raise ValueError(f"{value_col} is not numeric")

        data1 = self.df[self.df[group_col] == group1][value_col].dropna()
        data2 = self.df[self.df[group_col] == group2][value_col].dropna()

        if len(data1) < 2 or len(data2) < 2:
            raise ValueError("Insufficient data for t-test")

        t_stat, p_value = ttest_ind(data1, data2)

        # Calculate effect size (Cohen's d)
        pooled_std = np.sqrt(
            ((len(data1) - 1) * data1.std() ** 2 + (len(data2) - 1) * data2.std() ** 2)
            / (len(data1) + len(data2) - 2)
        )
        cohens_d = (
            abs(data1.mean() - data2.mean()) / pooled_std if pooled_std > 0 else 0
        )

        return {
            "test": "Independent t-test",
            "group1": group1,
            "group2": group2,
            "t_statistic": t_stat,
            "p_value": p_value,
            "significant": p_value < 0.05,
            "cohens_d": cohens_d,
            "effect_size": self._interpret_effect_size(cohens_d),
            "mean_group1": data1.mean(),
            "mean_group2": data2.mean(),
            "std_group1": data1.std(),
            "std_group2": data2.std(),
            "sample_size1": len(data1),
            "sample_size2": len(data2),
        }

    def perform_anova(self, group_col: str, value_col: str) -> Dict[str, Any]:
        """
        Perform one-way ANOVA for multiple groups

        Args:
            group_col: Column containing group labels
            value_col: Numeric column to compare

        Returns:
            Dictionary with test results
        """
        if value_col not in self.numeric_cols:
            raise ValueError(f"{value_col} is not numeric")

        groups = self.df[group_col].dropna().unique()
        group_data = [
            self.df[self.df[group_col] == group][value_col].dropna() for group in groups
        ]
        group_data = [g for g in group_data if len(g) > 1]

        if len(group_data) < 2:
            raise ValueError("Need at least 2 groups with sufficient data")

        f_stat, p_value = f_oneway(*group_data)

        # Calculate eta squared (effect size)
        ss_between = sum(
            [len(g) * (g.mean() - self.df[value_col].mean()) ** 2 for g in group_data]
        )
        ss_total = sum(
            [
                (val - self.df[value_col].mean()) ** 2
                for val in self.df[value_col].dropna()
            ]
        )
        eta_squared = ss_between / ss_total if ss_total > 0 else 0

        return {
            "test": "One-way ANOVA",
            "groups": [g.name for g in group_data],
            "f_statistic": f_stat,
            "p_value": p_value,
            "significant": p_value < 0.05,
            "eta_squared": eta_squared,
            "effect_size": self._interpret_effect_size(np.sqrt(eta_squared)),
            "group_means": {
                group: data.mean() for group, data in zip(groups, group_data)
            },
            "grand_mean": self.df[value_col].mean(),
        }

    def perform_correlation(
        self, col1: str, col2: str, method: str = "pearson"
    ) -> Dict[str, Any]:
        """
        Perform correlation analysis between two columns

        Args:
            col1: First column
            col2: Second column
            method: 'pearson' or 'spearman'

        Returns:
            Dictionary with correlation results
        """
        if col1 not in self.numeric_cols or col2 not in self.numeric_cols:
            raise ValueError("Both columns must be numeric")

        data = self.df[[col1, col2]].dropna()

        if method == "pearson":
            corr, p_value = pearsonr(data[col1], data[col2])
        else:
            corr, p_value = spearmanr(data[col1], data[col2])

        return {
            "method": method,
            "variable1": col1,
            "variable2": col2,
            "correlation": corr,
            "p_value": p_value,
            "significant": p_value < 0.05,
            "strength": self._interpret_correlation_strength(abs(corr)),
            "direction": "positive" if corr > 0 else "negative",
            "sample_size": len(data),
        }

    def perform_chi_square(self, col1: str, col2: str) -> Dict[str, Any]:
        """
        Perform Chi-square test for independence between categorical variables

        Args:
            col1: First categorical column
            col2: Second categorical column

        Returns:
            Dictionary with test results
        """
        if col1 not in self.categorical_cols or col2 not in self.categorical_cols:
            raise ValueError("Both columns must be categorical")

        contingency_table = pd.crosstab(self.df[col1], self.df[col2])
        chi2, p_value, dof, expected = chi2_contingency(contingency_table)

        # Calculate Cramér's V (effect size)
        n = contingency_table.sum().sum()
        cramers_v = (
            np.sqrt(chi2 / (n * (min(contingency_table.shape) - 1))) if n > 0 else 0
        )

        return {
            "test": "Chi-square test of independence",
            "variable1": col1,
            "variable2": col2,
            "chi2_statistic": chi2,
            "p_value": p_value,
            "degrees_of_freedom": dof,
            "significant": p_value < 0.05,
            "cramers_v": cramers_v,
            "effect_size": self._interpret_effect_size(cramers_v),
            "contingency_table": contingency_table,
        }

    def linear_regression(
        self, target_col: str, feature_cols: List[str]
    ) -> Dict[str, Any]:
        """
        Perform linear regression analysis

        Args:
            target_col: Target variable (dependent)
            feature_cols: Feature variables (independent)

        Returns:
            Dictionary with regression results
        """
        if target_col not in self.numeric_cols:
            raise ValueError(f"{target_col} is not numeric")

        # Prepare data
        X = self.df[feature_cols].select_dtypes(include=[np.number]).dropna()
        y = self.df.loc[X.index, target_col]

        if len(X) < len(feature_cols) + 1:
            raise ValueError("Insufficient data for regression")

        # Perform regression
        model = LinearRegression()
        model.fit(X, y)
        y_pred = model.predict(X)

        # Calculate metrics
        r2 = r2_score(y, y_pred)
        adj_r2 = 1 - (1 - r2) * (len(y) - 1) / (len(y) - len(feature_cols) - 1)
        rmse = np.sqrt(mean_squared_error(y, y_pred))

        # Create coefficients DataFrame
        coefficients = pd.DataFrame(
            {
                "Feature": ["Intercept"] + feature_cols,
                "Coefficient": [model.intercept_] + list(model.coef_),
            }
        )

        return {
            "model": model,
            "target": target_col,
            "features": feature_cols,
            "r_squared": r2,
            "adjusted_r_squared": adj_r2,
            "rmse": rmse,
            "coefficients": coefficients,
            "predictions": y_pred,
            "actual": y,
            "sample_size": len(y),
        }

    def perform_pca(self, n_components: int = 2) -> Dict[str, Any]:
        """
        Perform Principal Component Analysis

        Args:
            n_components: Number of principal components

        Returns:
            Dictionary with PCA results
        """
        if len(self.numeric_cols) < 2:
            raise ValueError("Need at least 2 numeric columns for PCA")

        # Standardize data
        X = self.df[self.numeric_cols].dropna()
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # Perform PCA
        pca = PCA(n_components=min(n_components, len(self.numeric_cols)))
        pca_result = pca.fit_transform(X_scaled)

        # Create results DataFrame
        pca_df = pd.DataFrame(
            pca_result, columns=[f"PC{i+1}" for i in range(pca_result.shape[1])]
        )

        # Add component names
        for i, col in enumerate(self.numeric_cols):
            pca_df[col] = X[col].values

        # Calculate variance explained
        variance_ratio = pca.explained_variance_ratio_
        cumulative_variance = np.cumsum(variance_ratio)

        # Component loadings
        loadings = pd.DataFrame(
            pca.components_.T,
            columns=[f"PC{i+1}" for i in range(pca_result.shape[1])],
            index=self.numeric_cols,
        )

        return {
            "pca": pca,
            "scaler": scaler,
            "result": pca_df,
            "variance_ratio": variance_ratio,
            "cumulative_variance": cumulative_variance,
            "loadings": loadings,
            "n_components": pca_result.shape[1],
            "n_samples": len(X),
        }

    def time_series_forecast(
        self, date_col: str, value_col: str, periods: int = 10
    ) -> Dict[str, Any]:
        """
        Simple time series forecasting using linear trend

        Args:
            date_col: Date column
            value_col: Value column to forecast
            periods: Number of periods to forecast

        Returns:
            Dictionary with forecast results
        """
        if date_col not in self.df.columns:
            raise ValueError(f"{date_col} not found")

        if value_col not in self.numeric_cols:
            raise ValueError(f"{value_col} is not numeric")

        # Prepare time series data
        df_ts = self.df[[date_col, value_col]].dropna().copy()
        df_ts[date_col] = pd.to_datetime(df_ts[date_col])
        df_ts = df_ts.sort_values(date_col)

        # Create time index
        df_ts["time_index"] = range(len(df_ts))

        # Fit linear regression
        X = df_ts["time_index"].values.reshape(-1, 1)
        y = df_ts[value_col].values
        model = LinearRegression()
        model.fit(X, y)

        # Generate forecast
        last_date = df_ts[date_col].max()
        future_indices = np.arange(len(df_ts), len(df_ts) + periods).reshape(-1, 1)
        forecast_values = model.predict(future_indices)

        # Create forecast dates
        date_diff = (
            (df_ts[date_col].iloc[-1] - df_ts[date_col].iloc[-2]).days
            if len(df_ts) > 1
            else 1
        )
        forecast_dates = [
            last_date + pd.Timedelta(days=date_diff * (i + 1)) for i in range(periods)
        ]

        # Calculate forecast intervals (simplified)
        residuals = y - model.predict(X)
        residual_std = residuals.std()
        forecast_upper = forecast_values + 1.96 * residual_std
        forecast_lower = forecast_values - 1.96 * residual_std

        return {
            "model": model,
            "historical_dates": df_ts[date_col].tolist(),
            "historical_values": y.tolist(),
            "forecast_dates": forecast_dates,
            "forecast_values": forecast_values.tolist(),
            "forecast_lower": forecast_lower.tolist(),
            "forecast_upper": forecast_upper.tolist(),
            "r_squared": r2_score(y, model.predict(X)),
            "trend_slope": model.coef_[0],
            "trend_intercept": model.intercept_,
        }

    def normality_test(self, col: str) -> Dict[str, Any]:
        """
        Perform Shapiro-Wilk normality test

        Args:
            col: Column to test for normality

        Returns:
            Dictionary with test results
        """
        if col not in self.numeric_cols:
            raise ValueError(f"{col} is not numeric")

        data = self.df[col].dropna()

        if len(data) < 3:
            raise ValueError("Need at least 3 samples for normality test")

        if len(data) > 5000:
            # For large datasets, use Kolmogorov-Smirnov
            data_norm = (data - data.mean()) / data.std()
            statistic, p_value = stats.kstest(data_norm, "norm")
            test_name = "Kolmogorov-Smirnov (large sample)"
        else:
            statistic, p_value = stats.shapiro(data)
            test_name = "Shapiro-Wilk"

        return {
            "test": test_name,
            "variable": col,
            "statistic": statistic,
            "p_value": p_value,
            "is_normal": p_value > 0.05,
            "sample_size": len(data),
            "skewness": data.skew(),
            "kurtosis": data.kurtosis(),
        }

    def descriptive_statistics_full(self) -> pd.DataFrame:
        """
        Generate comprehensive descriptive statistics

        Returns:
            DataFrame with descriptive statistics
        """
        numeric_df = self.df[self.numeric_cols]

        stats_df = pd.DataFrame(
            {
                "Mean": numeric_df.mean(),
                "Median": numeric_df.median(),
                "Mode": (
                    numeric_df.mode().iloc[0] if not numeric_df.mode().empty else np.nan
                ),
                "Std Dev": numeric_df.std(),
                "Variance": numeric_df.var(),
                "Skewness": numeric_df.skew(),
                "Kurtosis": numeric_df.kurtosis(),
                "Min": numeric_df.min(),
                "Q1 (25%)": numeric_df.quantile(0.25),
                "Median (50%)": numeric_df.quantile(0.50),
                "Q3 (75%)": numeric_df.quantile(0.75),
                "Max": numeric_df.max(),
                "Range": numeric_df.max() - numeric_df.min(),
                "IQR": numeric_df.quantile(0.75) - numeric_df.quantile(0.25),
                "Missing (%)": (numeric_df.isnull().sum() / len(numeric_df) * 100),
                "Unique": numeric_df.nunique(),
            }
        )

        return stats_df.round(4)

    def _interpret_effect_size(self, effect: float) -> str:
        """Interpret Cohen's d effect size"""
        if effect < 0.2:
            return "Very small"
        elif effect < 0.5:
            return "Small"
        elif effect < 0.8:
            return "Medium"
        else:
            return "Large"

    def _interpret_correlation_strength(self, corr: float) -> str:
        """Interpret correlation strength"""
        if corr < 0.3:
            return "Weak"
        elif corr < 0.7:
            return "Moderate"
        else:
            return "Strong"


def create_regression_plot(
    df: pd.DataFrame, target: str, predicted: np.ndarray
) -> go.Figure:
    """
    Create regression plot with actual vs predicted values

    Args:
        df: DataFrame with actual values
        target: Target column name
        predicted: Predicted values array

    Returns:
        Plotly figure
    """
    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Actual vs Predicted", "Residuals Plot"),
        specs=[[{"type": "scatter"}, {"type": "scatter"}]],
    )

    # Actual vs Predicted
    fig.add_trace(
        go.Scatter(
            x=df[target].values[: len(predicted)],
            y=predicted,
            mode="markers",
            name="Predictions",
            marker=dict(size=8, opacity=0.6, color="#1E88E5"),
        ),
        row=1,
        col=1,
    )

    # Perfect prediction line
    min_val = min(df[target].min(), predicted.min())
    max_val = max(df[target].max(), predicted.max())
    fig.add_trace(
        go.Scatter(
            x=[min_val, max_val],
            y=[min_val, max_val],
            mode="lines",
            name="Perfect Prediction",
            line=dict(color="red", dash="dash"),
        ),
        row=1,
        col=1,
    )

    # Residuals
    residuals = df[target].values[: len(predicted)] - predicted
    fig.add_trace(
        go.Scatter(
            x=predicted,
            y=residuals,
            mode="markers",
            name="Residuals",
            marker=dict(size=8, opacity=0.6, color="#E53935"),
        ),
        row=1,
        col=2,
    )

    # Zero line for residuals
    fig.add_hline(y=0, line_dash="dash", line_color="gray", row=1, col=2)

    fig.update_layout(
        height=500,
        showlegend=True,
        template="plotly_white",
        title_text="Regression Analysis",
    )

    fig.update_xaxes(title_text="Actual Values", row=1, col=1)
    fig.update_yaxes(title_text="Predicted Values", row=1, col=1)
    fig.update_xaxes(title_text="Predicted Values", row=1, col=2)
    fig.update_yaxes(title_text="Residuals", row=1, col=2)

    return fig


def create_pca_scatter(pca_result: pd.DataFrame, color_col: str = None) -> go.Figure:
    """
    Create PCA scatter plot

    Args:
        pca_result: PCA results DataFrame
        color_col: Column for coloring points

    Returns:
        Plotly figure
    """
    if pca_result.shape[1] >= 2:
        if color_col and color_col in pca_result.columns:
            fig = px.scatter(
                pca_result,
                x="PC1",
                y="PC2",
                color=color_col,
                title="PCA Visualization",
                template="plotly_white",
                hover_data=[
                    col for col in pca_result.columns if col not in ["PC1", "PC2"]
                ],
            )
        else:
            fig = px.scatter(
                pca_result,
                x="PC1",
                y="PC2",
                title="PCA Visualization",
                template="plotly_white",
            )

        # Add explained variance to labels
        fig.update_layout(
            height=500,
            xaxis_title="First Principal Component",
            yaxis_title="Second Principal Component",
        )

        return fig
    else:
        return go.Figure()


def create_forecast_plot(forecast_result: Dict[str, Any]) -> go.Figure:
    """
    Create time series forecast plot

    Args:
        forecast_result: Result from time_series_forecast

    Returns:
        Plotly figure
    """
    fig = go.Figure()

    # Historical data
    fig.add_trace(
        go.Scatter(
            x=forecast_result["historical_dates"],
            y=forecast_result["historical_values"],
            mode="lines+markers",
            name="Historical",
            line=dict(color="#1E88E5", width=2),
            marker=dict(size=4),
        )
    )

    # Forecast data
    fig.add_trace(
        go.Scatter(
            x=forecast_result["forecast_dates"],
            y=forecast_result["forecast_values"],
            mode="lines+markers",
            name="Forecast",
            line=dict(color="#E53935", width=2, dash="dash"),
            marker=dict(size=6, color="#E53935"),
        )
    )

    # Confidence interval
    fig.add_trace(
        go.Scatter(
            x=forecast_result["forecast_dates"]
            + forecast_result["forecast_dates"][::-1],
            y=forecast_result["forecast_upper"]
            + forecast_result["forecast_lower"][::-1],
            fill="toself",
            fillcolor="rgba(229, 57, 53, 0.2)",
            line=dict(color="rgba(255,255,255,0)"),
            name="95% Confidence Interval",
        )
    )

    fig.update_layout(
        title="Time Series Forecast",
        xaxis_title="Date",
        yaxis_title="Value",
        template="plotly_white",
        height=500,
        hovermode="x unified",
    )

    return fig
