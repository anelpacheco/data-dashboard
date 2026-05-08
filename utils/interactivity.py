"""
Interactivity Utilities - Advanced interactive widgets and dynamic filtering
Author: Data Dashboard Team
Version: 1.0.0
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional, Callable
import plotly.express as px
import plotly.graph_objects as go


class InteractiveDashboard:
    """Advanced interactive dashboard with dynamic widgets"""

    def __init__(self, df: pd.DataFrame):
        """
        Initialize InteractiveDashboard with dataframe

        Args:
            df: pandas DataFrame for interactive analysis
        """
        self.df = df
        self.filters = {}
        self.filtered_df = df.copy()

    def create_filter_widgets(self) -> pd.DataFrame:
        """
        Create dynamic filter widgets for all columns

        Returns:
            Filtered DataFrame based on widget selections
        """
        self.filtered_df = self.df.copy()
        self.filters = {}

        st.markdown("### 🔍 Dynamic Filters")
        st.markdown("Adjust the filters below to explore your data interactively")

        # Create columns for filters
        cols = st.columns(min(3, len(self.df.columns)))

        for idx, col in enumerate(self.df.columns):
            with cols[idx % 3]:
                col_type = self.df[col].dtype

                if pd.api.types.is_numeric_dtype(col_type):
                    # Numeric column filter - range slider
                    min_val = float(self.df[col].min())
                    max_val = float(self.df[col].max())

                    if min_val != max_val:
                        range_val = st.slider(
                            f"{col}",
                            min_value=min_val,
                            max_value=max_val,
                            value=(min_val, max_val),
                            key=f"filter_{col}",
                            help=f"Filter {col} between {min_val:.2f} and {max_val:.2f}",
                        )
                        self.filters[col] = range_val
                        self.filtered_df = self.filtered_df[
                            (self.filtered_df[col] >= range_val[0])
                            & (self.filtered_df[col] <= range_val[1])
                        ]

                elif pd.api.types.is_datetime64_any_dtype(col_type):
                    # Datetime column filter - date range
                    min_date = self.df[col].min()
                    max_date = self.df[col].max()

                    if min_date != max_date:
                        date_range = st.date_input(
                            f"{col}",
                            value=(min_date, max_date),
                            key=f"filter_{col}",
                            help=f"Filter {col} between dates",
                        )
                        if len(date_range) == 2:
                            self.filters[col] = date_range
                            self.filtered_df = self.filtered_df[
                                (self.filtered_df[col] >= pd.to_datetime(date_range[0]))
                                & (
                                    self.filtered_df[col]
                                    <= pd.to_datetime(date_range[1])
                                )
                            ]

                else:
                    # Categorical column filter - multiselect
                    unique_vals = self.df[col].dropna().unique().tolist()
                    if len(unique_vals) > 1:
                        selected_vals = st.multiselect(
                            f"{col}",
                            options=unique_vals,
                            default=unique_vals[: min(5, len(unique_vals))],
                            key=f"filter_{col}",
                            help=f"Filter {col} by selected values",
                        )
                        if selected_vals:
                            self.filters[col] = selected_vals
                            self.filtered_df = self.filtered_df[
                                self.filtered_df[col].isin(selected_vals)
                            ]

        return self.filtered_df

    def create_quick_filters(self) -> pd.DataFrame:
        """
        Create quick filter buttons for common operations

        Returns:
            Filtered DataFrame
        """
        st.markdown("### ⚡ Quick Filters")

        col1, col2, col3, col4 = st.columns(4)

        self.filtered_df = self.df.copy()

        with col1:
            # Filter by missing values
            if st.button("🔍 Show Rows with Missing Values", use_container_width=True):
                missing_mask = self.df.isnull().any(axis=1)
                self.filtered_df = self.df[missing_mask]
                st.info(f"Showing {len(self.filtered_df)} rows with missing values")

        with col2:
            # Filter by duplicates
            if st.button("🔄 Show Duplicate Rows", use_container_width=True):
                duplicate_mask = self.df.duplicated(keep=False)
                self.filtered_df = self.df[duplicate_mask]
                st.info(f"Showing {len(self.filtered_df)} duplicate rows")

        with col3:
            # Filter by outliers (IQR method)
            if st.button("📊 Show Outliers", use_container_width=True):
                outlier_mask = pd.Series([False] * len(self.df))
                numeric_cols = self.df.select_dtypes(include=[np.number]).columns
                for col in numeric_cols:
                    Q1 = self.df[col].quantile(0.25)
                    Q3 = self.df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    col_outliers = (self.df[col] < Q1 - 1.5 * IQR) | (
                        self.df[col] > Q3 + 1.5 * IQR
                    )
                    outlier_mask = outlier_mask | col_outliers
                self.filtered_df = self.df[outlier_mask]
                st.info(f"Showing {len(self.filtered_df)} rows with outliers")

        with col4:
            # Reset all filters
            if st.button("🔄 Reset All Filters", use_container_width=True):
                self.filtered_df = self.df.copy()
                st.success("All filters reset!")
                st.rerun()

        return self.filtered_df

    def create_search_box(self) -> pd.DataFrame:
        """
        Create global search box

        Returns:
            Filtered DataFrame based on search term
        """
        st.markdown("### 🔎 Global Search")

        search_term = st.text_input(
            "Search across all columns",
            placeholder="Type anything to search...",
            help="Finds matches in any column (case-insensitive)",
        )

        self.filtered_df = self.df.copy()

        if search_term:
            # Search across all columns
            mask = (
                self.filtered_df.astype(str)
                .apply(lambda x: x.str.contains(search_term, case=False, na=False))
                .any(axis=1)
            )
            self.filtered_df = self.filtered_df[mask]
            st.info(f"Found {len(self.filtered_df)} rows matching '{search_term}'")

        return self.filtered_df

    def create_dynamic_metrics(self) -> None:
        """Display dynamic metrics based on filtered data"""
        st.markdown("### 📊 Live Metrics")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Rows",
                f"{len(self.filtered_df):,}",
                delta=(
                    f"{len(self.filtered_df) - len(self.df):+d}"
                    if len(self.filtered_df) != len(self.df)
                    else None
                ),
                help="Number of rows after filtering",
            )

        with col2:
            numeric_cols = self.filtered_df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                avg_value = self.filtered_df[numeric_cols[0]].mean()
                st.metric(
                    f"Avg {numeric_cols[0]}",
                    f"{avg_value:.2f}",
                    help=f"Average of {numeric_cols[0]} after filtering",
                )
            else:
                st.metric("Avg Value", "N/A")

        with col3:
            missing_count = self.filtered_df.isnull().sum().sum()
            st.metric(
                "Missing Values",
                f"{missing_count:,}",
                delta=(
                    f"-{missing_count}"
                    if missing_count < self.df.isnull().sum().sum()
                    else None
                ),
                help="Total missing values after filtering",
            )

        with col4:
            unique_count = self.filtered_df.nunique().sum()
            st.metric(
                "Unique Values",
                f"{unique_count:,}",
                help="Total unique values across all columns",
            )

    def create_interactive_table(self, max_rows: int = 100) -> None:
        """
        Create interactive data table with sorting and pagination

        Args:
            max_rows: Maximum rows to display
        """
        st.markdown("### 📋 Interactive Data Table")

        # Display options
        col1, col2 = st.columns(2)
        with col1:
            rows_to_show = st.slider(
                "Rows to display",
                min_value=10,
                max_value=min(500, len(self.filtered_df)),
                value=min(100, len(self.filtered_df)),
                step=10,
            )

        with col2:
            columns_to_show = st.multiselect(
                "Columns to display",
                options=self.filtered_df.columns.tolist(),
                default=self.filtered_df.columns.tolist()[
                    : min(5, len(self.filtered_df.columns))
                ],
            )

        # Display table
        if columns_to_show:
            display_df = self.filtered_df[columns_to_show].head(rows_to_show)
        else:
            display_df = self.filtered_df.head(rows_to_show)

        st.dataframe(display_df, use_container_width=True, height=400)

        # Export option
        csv = self.filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Export Filtered Data as CSV",
            data=csv,
            file_name=f"filtered_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    def create_live_chart(
        self, chart_type: str, x_col: str, y_col: str = None, color_col: str = None
    ) -> go.Figure:
        """
        Create live updating chart based on filtered data

        Args:
            chart_type: Type of chart ('line', 'bar', 'scatter')
            x_col: X-axis column
            y_col: Y-axis column (for bar/scatter)
            color_col: Color grouping column

        Returns:
            Plotly figure
        """
        if chart_type == "line":
            fig = px.line(
                self.filtered_df,
                x=x_col,
                y=y_col,
                color=color_col,
                title=f"Live {chart_type.title()} Chart",
                template="plotly_white",
            )
        elif chart_type == "bar":
            fig = px.bar(
                self.filtered_df,
                x=x_col,
                y=y_col,
                color=color_col,
                title=f"Live {chart_type.title()} Chart",
                template="plotly_white",
                barmode="group",
            )
        else:  # scatter
            fig = px.scatter(
                self.filtered_df,
                x=x_col,
                y=y_col,
                color=color_col,
                title=f"Live {chart_type.title()} Chart",
                template="plotly_white",
            )

        fig.update_layout(height=500, hovermode="closest")

        return fig

    def create_parameter_explorer(self) -> Dict[str, Any]:
        """
        Create parameter explorer for what-if analysis

        Returns:
            Dictionary with parameter values
        """
        st.markdown("### 🎛️ Parameter Explorer (What-If Analysis)")

        params = {}
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns

        if len(numeric_cols) > 0:
            col1, col2, col3 = st.columns(3)

            with col1:
                params["target_col"] = st.selectbox(
                    "Target Column", numeric_cols, key="target_col"
                )

            with col2:
                params["param1"] = st.selectbox(
                    "Parameter 1",
                    numeric_cols,
                    index=min(1, len(numeric_cols) - 1),
                    key="param1",
                )

            with col3:
                if len(numeric_cols) > 2:
                    params["param2"] = st.selectbox(
                        "Parameter 2",
                        numeric_cols,
                        index=min(2, len(numeric_cols) - 1),
                        key="param2",
                    )

            # Parameter values
            st.markdown("**Adjust parameters to see impact:**")

            param_cols = st.columns(len(numeric_cols[:3]))

            for idx, col in enumerate(numeric_cols[:3]):
                with param_cols[idx]:
                    min_val = float(self.df[col].min())
                    max_val = float(self.df[col].max())
                    params[f"{col}_value"] = st.slider(
                        f"{col}",
                        min_value=min_val,
                        max_value=max_val,
                        value=(min_val + max_val) / 2,
                        key=f"param_{col}",
                    )

            # Calculate impact
            if "target_col" in params and "param1" in params:
                st.markdown("**📈 Impact Analysis:**")

                # Simple linear regression simulation
                target = params["target_col"]
                p1 = params["param1"]
                p1_value = params.get(f"{p1}_value", 0)

                # Calculate correlation and prediction
                correlation = self.df[target].corr(self.df[p1])
                predicted_value = self.df[target].mean() + correlation * (
                    p1_value - self.df[p1].mean()
                )

                col1, col2 = st.columns(2)
                with col1:
                    st.metric(
                        f"Predicted {target}",
                        f"{predicted_value:.2f}",
                        delta=f"Based on {p1}={p1_value:.2f}",
                        help=f"Correlation: {correlation:.3f}",
                    )

                with col2:
                    st.metric(
                        f"Correlation",
                        f"{correlation:.3f}",
                        delta=(
                            "Strong"
                            if abs(correlation) > 0.7
                            else "Moderate" if abs(correlation) > 0.3 else "Weak"
                        ),
                        help=f"Relationship between {target} and {p1}",
                    )

        return params


class SessionStateManager:
    """Manage session state persistence across pages"""

    @staticmethod
    def save_filter_state(filter_name: str, filter_value: Any):
        """Save filter state to session"""
        if "saved_filters" not in st.session_state:
            st.session_state.saved_filters = {}
        st.session_state.saved_filters[filter_name] = filter_value

    @staticmethod
    def load_filter_state(filter_name: str) -> Any:
        """Load filter state from session"""
        if "saved_filters" in st.session_state:
            return st.session_state.saved_filters.get(filter_name)
        return None

    @staticmethod
    def clear_all_filters():
        """Clear all saved filters"""
        if "saved_filters" in st.session_state:
            st.session_state.saved_filters = {}

    @staticmethod
    def save_chart_config(config_name: str, config: Dict):
        """Save chart configuration"""
        if "saved_charts" not in st.session_state:
            st.session_state.saved_charts = {}
        st.session_state.saved_charts[config_name] = config

    @staticmethod
    def load_chart_config(config_name: str) -> Dict:
        """Load chart configuration"""
        if "saved_charts" in st.session_state:
            return st.session_state.saved_charts.get(config_name, {})
        return {}


def create_animated_transition(
    df: pd.DataFrame, column: str, frames: int = 30
) -> go.Figure:
    """
    Create animated chart showing transition over time

    Args:
        df: DataFrame with datetime column
        column: Column to animate
        frames: Number of animation frames

    Returns:
        Animated Plotly figure
    """
    if "datetime" not in df.columns and not any(
        pd.api.types.is_datetime64_any_dtype(df[col]) for col in df.columns
    ):
        # Create synthetic time dimension
        df = df.copy()
        df["datetime"] = pd.date_range(start="2024-01-01", periods=len(df), freq="D")

    date_col = (
        "datetime"
        if "datetime" in df.columns
        else df.select_dtypes(include=["datetime64"]).columns[0]
    )

    fig = px.scatter(
        df,
        x=df.index,
        y=column,
        animation_frame=date_col,
        title=f"Animated Transition of {column}",
        template="plotly_white",
        range_y=[df[column].min(), df[column].max()],
    )

    fig.update_layout(height=500, xaxis_title="Index", yaxis_title=column)

    return fig


def create_dynamic_dashboard(
    df: pd.DataFrame, title: str = "Interactive Dashboard"
) -> None:
    """
    Create a complete dynamic dashboard

    Args:
        df: DataFrame to visualize
        title: Dashboard title
    """
    st.markdown(f"## 📊 {title}")

    # Initialize dashboard
    dashboard = InteractiveDashboard(df)

    # Tabs for different interactive features
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "🔍 Dynamic Filters",
            "📊 Live Charts",
            "🎛️ Parameter Explorer",
            "💾 Saved Views",
        ]
    )

    with tab1:
        # Quick filters
        filtered_df = dashboard.create_quick_filters()

        # Search box
        filtered_df = dashboard.create_search_box()

        # Dynamic filters
        filtered_df = dashboard.create_filter_widgets()

        # Update dashboard's filtered_df
        dashboard.filtered_df = filtered_df

        # Display metrics
        dashboard.create_dynamic_metrics()

        # Interactive table
        dashboard.create_interactive_table()

    with tab2:
        st.markdown("### 📈 Live Updating Charts")

        if len(filtered_df) > 0:
            # Chart configuration
            col1, col2 = st.columns(2)

            with col1:
                chart_type = st.selectbox(
                    "Chart Type", ["scatter", "line", "bar"], key="live_chart_type"
                )

            with col2:
                numeric_cols = filtered_df.select_dtypes(
                    include=[np.number]
                ).columns.tolist()
                if numeric_cols:
                    x_col = st.selectbox("X-axis", filtered_df.columns, key="live_x")
                    y_col = st.selectbox("Y-axis", numeric_cols, key="live_y")

                    categorical_cols = filtered_df.select_dtypes(
                        include=["object"]
                    ).columns.tolist()
                    color_col = st.selectbox(
                        "Color by", ["None"] + categorical_cols, key="live_color"
                    )

                    if st.button("Generate Live Chart", use_container_width=True):
                        fig = dashboard.create_live_chart(
                            chart_type,
                            x_col,
                            y_col,
                            None if color_col == "None" else color_col,
                        )
                        st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning("No numeric columns available for charting")
        else:
            st.info("No data available after filtering")

    with tab3:
        # Parameter explorer
        params = dashboard.create_parameter_explorer()

        # Save parameters
        if st.button("💾 Save Current Parameters", use_container_width=True):
            SessionStateManager.save_filter_state("saved_params", params)
            st.success("Parameters saved!")

    with tab4:
        st.markdown("### 💾 Saved Configurations")

        # Load saved filters
        saved_params = SessionStateManager.load_filter_state("saved_params")
        if saved_params:
            st.markdown("**Saved Parameters:**")
            st.json(saved_params)

        # Clear saved data
        if st.button("🗑️ Clear All Saved Data", use_container_width=True):
            SessionStateManager.clear_all_filters()
            st.success("All saved data cleared!")
            st.rerun()
