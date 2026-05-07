"""
Data Visualization Utilities - Advanced plotting functions
Author: Data Dashboard Team
Version: 1.0.0
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict, List, Tuple, Any, Optional


class DataVisualizer:
    """Advanced data visualization class with multiple chart types"""

    def __init__(self, df: pd.DataFrame):
        """
        Initialize DataVisualizer with dataframe

        Args:
            df: pandas DataFrame to visualize
        """
        self.df = df
        self.color_palette = px.colors.qualitative.Plotly
        self.theme = "plotly_white"

    def get_chart_configuration(self) -> Dict[str, Any]:
        """Get available chart configurations based on data types"""
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = self.df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()
        datetime_cols = self.df.select_dtypes(include=["datetime64"]).columns.tolist()

        return {
            "numeric": numeric_cols,
            "categorical": categorical_cols,
            "datetime": datetime_cols,
            "has_numeric": len(numeric_cols) > 0,
            "has_categorical": len(categorical_cols) > 0,
            "has_datetime": len(datetime_cols) > 0,
        }

    def create_scatter_plot(
        self,
        x_col: str,
        y_col: str,
        color_col: str = None,
        size_col: str = None,
        title: str = None,
    ) -> go.Figure:
        """Create interactive scatter plot"""
        if title is None:
            title = f"{y_col} vs {x_col}"

        fig = px.scatter(
            self.df,
            x=x_col,
            y=y_col,
            color=color_col if color_col and color_col != "None" else None,
            size=size_col if size_col and size_col != "None" else None,
            title=title,
            template=self.theme,
            color_continuous_scale="Viridis",
            hover_data=self.df.columns.tolist()[:5],  # Show first 5 columns on hover
        )

        # Update layout for better appearance
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title=y_col,
            hovermode="closest",
            width=None,
            height=500,
        )

        return fig

    def create_line_chart(
        self, x_col: str, y_cols: List[str], title: str = None
    ) -> go.Figure:
        """Create interactive line chart with multiple lines"""
        if title is None:
            title = f"Trend Analysis"

        fig = go.Figure()

        for i, y_col in enumerate(y_cols):
            fig.add_trace(
                go.Scatter(
                    x=self.df[x_col],
                    y=self.df[y_col],
                    mode="lines+markers",
                    name=y_col,
                    line=dict(
                        width=2, color=self.color_palette[i % len(self.color_palette)]
                    ),
                    marker=dict(size=6),
                )
            )

        fig.update_layout(
            title=title,
            xaxis_title=x_col,
            yaxis_title="Value",
            template=self.theme,
            hovermode="x unified",
            width=None,
            height=500,
            legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
        )

        return fig

    def create_bar_chart(
        self,
        x_col: str,
        y_col: str,
        color_col: str = None,
        orientation: str = "v",
        title: str = None,
    ) -> go.Figure:
        """Create bar chart (vertical or horizontal)"""
        if title is None:
            title = f"{y_col} by {x_col}"

        if orientation == "v":
            fig = px.bar(
                self.df,
                x=x_col,
                y=y_col,
                color=color_col if color_col and color_col != "None" else None,
                title=title,
                template=self.theme,
                color_discrete_sequence=self.color_palette,
                barmode="group",
            )
        else:
            fig = px.bar(
                self.df,
                y=x_col,
                x=y_col,
                color=color_col if color_col and color_col != "None" else None,
                title=title,
                template=self.theme,
                color_discrete_sequence=self.color_palette,
                orientation="h",
            )

        fig.update_layout(
            xaxis_title=x_col if orientation == "v" else y_col,
            yaxis_title=y_col if orientation == "v" else x_col,
            height=500,
        )

        return fig

    def create_histogram(
        self, col: str, bins: int = 30, color_col: str = None, title: str = None
    ) -> go.Figure:
        """Create histogram with distribution curve"""
        if title is None:
            title = f"Distribution of {col}"

        fig = px.histogram(
            self.df,
            x=col,
            nbins=bins,
            color=color_col if color_col and color_col != "None" else None,
            title=title,
            template=self.theme,
            marginal="box",  # Add box plot on margin
            opacity=0.7,
        )

        fig.update_layout(
            xaxis_title=col, yaxis_title="Frequency", height=500, bargap=0.1
        )

        return fig

    def create_box_plot(
        self, y_col: str, x_col: str = None, title: str = None
    ) -> go.Figure:
        """Create box plot for distribution analysis"""
        if title is None:
            title = f"Distribution of {y_col}"

        if x_col and x_col != "None":
            fig = px.box(
                self.df,
                x=x_col,
                y=y_col,
                title=title,
                template=self.theme,
                color=x_col,
                color_discrete_sequence=self.color_palette,
                points="outliers",  # Show outlier points
            )
        else:
            fig = px.box(
                self.df, y=y_col, title=title, template=self.theme, points="all"
            )

        fig.update_layout(
            yaxis_title=y_col, height=500, showlegend=False if not x_col else True
        )

        return fig

    def create_violin_plot(
        self, y_col: str, x_col: str = None, title: str = None
    ) -> go.Figure:
        """Create violin plot for detailed distribution"""
        if title is None:
            title = f"Distribution of {y_col}"

        if x_col and x_col != "None":
            fig = px.violin(
                self.df,
                x=x_col,
                y=y_col,
                title=title,
                template=self.theme,
                box=True,  # Show box plot inside violin
                points="outliers",
                color=x_col,
                color_discrete_sequence=self.color_palette,
            )
        else:
            fig = px.violin(
                self.df,
                y=y_col,
                title=title,
                template=self.theme,
                box=True,
                points="all",
            )

        fig.update_layout(yaxis_title=y_col, height=500)

        return fig

    def create_correlation_heatmap(self, title: str = None) -> go.Figure:
        """Create correlation heatmap for numeric columns"""
        numeric_df = self.df.select_dtypes(include=[np.number])

        if len(numeric_df.columns) < 2:
            raise ValueError("Need at least 2 numeric columns for correlation heatmap")

        corr_matrix = numeric_df.corr()

        if title is None:
            title = "Correlation Heatmap"

        fig = px.imshow(
            corr_matrix,
            text_auto=True,
            aspect="auto",
            title=title,
            color_continuous_scale="RdBu",
            template=self.theme,
            zmin=-1,
            zmax=1,
        )

        fig.update_layout(height=600, width=None)

        return fig

    def create_pie_chart(
        self, names_col: str, values_col: str, title: str = None, hole: float = 0
    ) -> go.Figure:
        """Create pie or donut chart"""
        if title is None:
            title = f"Distribution of {names_col}"

        # Aggregate data
        aggregated = self.df.groupby(names_col)[values_col].sum().reset_index()

        fig = px.pie(
            aggregated,
            names=names_col,
            values=values_col,
            title=title,
            template=self.theme,
            color_discrete_sequence=self.color_palette,
            hole=hole,
        )

        fig.update_layout(height=500, showlegend=True)

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            hovertemplate="<b>%{label}</b><br>Value: %{value}<br>Percentage: %{percent}<extra></extra>",
        )

        return fig

    def create_time_series(
        self, date_col: str, value_cols: List[str], title: str = None
    ) -> go.Figure:
        """Create time series plot with multiple metrics"""
        if title is None:
            title = "Time Series Analysis"

        # Ensure date column is datetime
        df_copy = self.df.copy()
        df_copy[date_col] = pd.to_datetime(df_copy[date_col])

        # Sort by date
        df_copy = df_copy.sort_values(date_col)

        fig = go.Figure()

        for i, value_col in enumerate(value_cols):
            fig.add_trace(
                go.Scatter(
                    x=df_copy[date_col],
                    y=df_copy[value_col],
                    mode="lines+markers",
                    name=value_col,
                    line=dict(
                        width=2, color=self.color_palette[i % len(self.color_palette)]
                    ),
                    marker=dict(size=4),
                )
            )

        fig.update_layout(
            title=title,
            xaxis_title=date_col,
            yaxis_title="Value",
            template=self.theme,
            hovermode="x unified",
            height=500,
            xaxis=dict(
                rangeselector=dict(
                    buttons=list(
                        [
                            dict(count=7, label="1w", step="day", stepmode="backward"),
                            dict(
                                count=1, label="1m", step="month", stepmode="backward"
                            ),
                            dict(
                                count=3, label="3m", step="month", stepmode="backward"
                            ),
                            dict(
                                count=6, label="6m", step="month", stepmode="backward"
                            ),
                            dict(step="all"),
                        ]
                    )
                ),
                rangeslider=dict(visible=True),
                type="date",
            ),
        )

        return fig

    def create_3d_scatter(
        self,
        x_col: str,
        y_col: str,
        z_col: str,
        color_col: str = None,
        title: str = None,
    ) -> go.Figure:
        """Create 3D scatter plot"""
        if title is None:
            title = f"3D Scatter Plot"

        fig = px.scatter_3d(
            self.df,
            x=x_col,
            y=y_col,
            z=z_col,
            color=color_col if color_col and color_col != "None" else None,
            title=title,
            template=self.theme,
            color_continuous_scale="Viridis",
        )

        fig.update_layout(
            height=600,
            scene=dict(xaxis_title=x_col, yaxis_title=y_col, zaxis_title=z_col),
        )

        return fig

    def create_area_chart(
        self, x_col: str, y_cols: List[str], title: str = None, stacked: bool = True
    ) -> go.Figure:
        """Create area chart (stacked or unstacked)"""
        if title is None:
            title = "Area Chart"

        fig = go.Figure()

        for i, y_col in enumerate(y_cols):
            fig.add_trace(
                go.Scatter(
                    x=self.df[x_col],
                    y=self.df[y_col],
                    mode="lines",
                    name=y_col,
                    fill="tonexty" if stacked else None,
                    line=dict(
                        width=1, color=self.color_palette[i % len(self.color_palette)]
                    ),
                    stackgroup="one" if stacked else None,
                )
            )

        fig.update_layout(
            title=title,
            xaxis_title=x_col,
            yaxis_title="Value",
            template=self.theme,
            height=500,
            hovermode="x unified",
        )

        return fig

    def create_pairplot(self, cols: List[str], title: str = None) -> go.Figure:
        """Create pairplot matrix for multiple variables (simplified)"""
        if title is None:
            title = "Pairwise Relationships"

        # For large datasets, take sample
        df_sample = self.df[cols].dropna()
        if len(df_sample) > 500:
            df_sample = df_sample.sample(500)

        from sklearn.preprocessing import StandardScaler

        # Create subplot grid
        n = len(cols)
        fig = make_subplots(
            rows=n,
            cols=n,
            subplot_titles=[
                f"{cols[i]} vs {cols[j]}" for i in range(n) for j in range(n)
            ],
            shared_xaxes=True,
            shared_yaxes=True,
        )

        for i, col_x in enumerate(cols):
            for j, col_y in enumerate(cols):
                if pd.api.types.is_numeric_dtype(
                    df_sample[col_x]
                ) and pd.api.types.is_numeric_dtype(df_sample[col_y]):
                    if i == j:
                        # Diagonal: histogram
                        fig.add_trace(
                            go.Histogram(x=df_sample[col_x], name=f"{col_x}"),
                            row=i + 1,
                            col=j + 1,
                        )
                    else:
                        # Off-diagonal: scatter plot
                        fig.add_trace(
                            go.Scatter(
                                x=df_sample[col_x],
                                y=df_sample[col_y],
                                mode="markers",
                                marker=dict(size=3, opacity=0.6),
                                showlegend=False,
                            ),
                            row=i + 1,
                            col=j + 1,
                        )
                else:
                    fig.add_trace(go.Scatter(), row=i + 1, col=j + 1)

        fig.update_layout(title=title, height=300 * n, width=300 * n, showlegend=False)

        return fig

    def create_gauge_chart(
        self, col: str, target: float = None, title: str = None
    ) -> go.Figure:
        """Create gauge chart for single metric"""
        if title is None:
            title = f"Current Value: {col}"

        current_value = self.df[col].iloc[-1] if len(self.df) > 0 else 0

        fig = go.Figure(
            go.Indicator(
                mode="gauge+number+delta",
                value=current_value,
                title={"text": title},
                delta={"reference": target} if target else {},
                gauge={
                    "axis": {"range": [None, self.df[col].max()]},
                    "bar": {"color": "darkblue"},
                    "steps": [
                        {
                            "range": [0, self.df[col].quantile(0.33)],
                            "color": "lightgreen",
                        },
                        {
                            "range": [
                                self.df[col].quantile(0.33),
                                self.df[col].quantile(0.66),
                            ],
                            "color": "yellow",
                        },
                        {
                            "range": [self.df[col].quantile(0.66), self.df[col].max()],
                            "color": "salmon",
                        },
                    ],
                    "threshold": {
                        "line": {"color": "red", "width": 4},
                        "thickness": 0.75,
                        "value": self.df[col].mean(),
                    },
                },
            )
        )

        fig.update_layout(height=400)

        return fig

    def create_parallel_coordinates(
        self, cols: List[str], color_col: str = None, title: str = None
    ) -> go.Figure:
        """Create parallel coordinates plot for multivariate analysis"""
        if title is None:
            title = "Parallel Coordinates Plot"

        df_normalized = self.df[cols].copy()

        # Normalize data for better visualization
        for col in cols:
            if pd.api.types.is_numeric_dtype(df_normalized[col]):
                min_val = df_normalized[col].min()
                max_val = df_normalized[col].max()
                if max_val != min_val:
                    df_normalized[col] = (df_normalized[col] - min_val) / (
                        max_val - min_val
                    )

        fig = px.parallel_coordinates(
            df_normalized,
            dimensions=cols,
            color=color_col if color_col and color_col in self.df.columns else None,
            color_continuous_scale=px.colors.diverging.Tealrose,
            title=title,
            template=self.theme,
        )

        fig.update_layout(height=600)

        return fig
