"""
Data Dashboard - Interactive Data Analysis Tool
Version: 1.0.0 - Working Version
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Page configuration - MUST BE FIRST
st.set_page_config(
    page_title="Data Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
    <style>
    .main-header {
        font-size: 2rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .stButton > button {
        background-color: #1E88E5;
        color: white;
        border-radius: 5px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
    .stButton > button:hover {
        background-color: #1565C0;
        color: white;
    }
    </style>
""",
    unsafe_allow_html=True,
)


# Initialize session state
def init_session_state():
    """Initialize session state variables"""
    if "data_loaded" not in st.session_state:
        st.session_state.data_loaded = False
    if "df" not in st.session_state:
        st.session_state.df = None
    if "original_df" not in st.session_state:
        st.session_state.original_df = None
    if "file_name" not in st.session_state:
        st.session_state.file_name = None


# Sidebar navigation
def sidebar_navigation():
    """Create sidebar navigation menu"""
    with st.sidebar:
        st.markdown("## 📊 Data Dashboard")
        st.markdown("---")

        page = st.radio(
            "Navigation",
            [
                "🏠 Home",
                "📂 Data Upload",
                "🔍 Data Explorer",
                "📈 Visualizations",
                "📊 Statistics",
            ],
            index=0,
        )

        st.markdown("---")

        # Show data status
        if st.session_state.data_loaded and st.session_state.df is not None:
            st.markdown("### 📈 Current Dataset")
            st.markdown(f"- Rows: {st.session_state.df.shape[0]:,}")
            st.markdown(f"- Columns: {st.session_state.df.shape[1]}")
            if st.session_state.file_name:
                st.markdown(f"- File: `{st.session_state.file_name}`")

        st.markdown("---")
        st.markdown("### ℹ️ Info")
        st.markdown("Version: 1.0.0")

        return page


# Home page
def home_page():
    """Render home page"""
    st.markdown(
        '<h1 class="main-header">📊 Welcome to Data Dashboard</h1>',
        unsafe_allow_html=True,
    )
    st.markdown("### Your Professional Interactive Data Analysis Tool")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("📂 Upload CSV", "Step 1", "Start here")
        st.write("Upload your CSV file to begin analysis")

    with col2:
        st.metric("🔍 Explore Data", "Step 2", "Preview and understand")
        st.write("View data structure, types, and basic info")

    with col3:
        st.metric("📊 Visualize", "Step 3", "Create insights")
        st.write("Generate interactive charts and plots")

    st.markdown("---")

    # Features
    st.markdown("## ✨ Features")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        ### 📊 Data Processing
        - ✅ **CSV/Excel Upload** - Support for multiple formats
        - ✅ **Data Preview** - View and explore your data
        - ✅ **Export Results** - Download cleaned datasets
        """)

    with col2:
        st.markdown("""
        ### 📈 Visualization & Analytics
        - ✅ **Interactive Charts** - Plotly visualizations
        - ✅ **Statistical Analysis** - Descriptive statistics
        - ✅ **Correlation Analysis** - Feature relationships
        """)

    # Quick stats if data loaded
    if st.session_state.data_loaded and st.session_state.df is not None:
        st.markdown("---")
        st.markdown("## 📊 Current Session Stats")
        df = st.session_state.df

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Rows", f"{df.shape[0]:,}")
        with col2:
            st.metric("Total Columns", df.shape[1])
        with col3:
            numeric_cols = df.select_dtypes(include=[np.number]).shape[1]
            st.metric("Numeric Columns", numeric_cols)
        with col4:
            st.metric("Memory", f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

    # Quick start guide
    with st.expander("🚀 Quick Start Guide"):
        st.markdown("""
        1. **Upload your data** - Go to Data Upload page
        2. **Explore your data** - Navigate to Data Explorer
        3. **Create visualizations** - Go to Visualizations tab
        4. **Get statistics** - Check Statistics page
        """)


# Data upload page
def data_upload_page():
    """Data upload page"""
    st.markdown("## 📂 Data Upload")
    st.markdown("Upload your CSV or Excel file to start analyzing data")

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["csv", "xlsx", "xls"],
        help="Supported formats: CSV, Excel (.xlsx, .xls)",
    )

    if uploaded_file is not None:
        if not st.session_state.data_loaded:
            with st.spinner("Loading data..."):
                file_extension = uploaded_file.name.split(".")[-1].lower()

                try:
                    if file_extension == "csv":
                        # Try different encodings
                        df = None
                        for encoding in ["utf-8", "latin1", "iso-8859-1", "cp1252"]:
                            try:
                                df = pd.read_csv(uploaded_file, encoding=encoding)
                                break
                            except:
                                continue
                        if df is None:
                            st.error("Could not read CSV file")
                            return
                    else:
                        df = pd.read_excel(uploaded_file)

                    # Clean column names
                    df.columns = (
                        df.columns.str.strip().str.replace(" ", "_").str.lower()
                    )

                    st.session_state.df = df
                    st.session_state.original_df = df.copy()
                    st.session_state.data_loaded = True
                    st.session_state.file_name = uploaded_file.name
                    st.success(f"✅ Successfully loaded: {uploaded_file.name}")

                except Exception as e:
                    st.error(f"Error loading file: {str(e)}")
                    return

    # Display data if loaded
    if st.session_state.data_loaded and st.session_state.df is not None:
        df = st.session_state.df

        st.markdown("---")
        st.markdown("## 📊 Data Overview")

        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Rows", f"{df.shape[0]:,}")
        with col2:
            st.metric("Total Columns", df.shape[1])
        with col3:
            missing = df.isnull().sum().sum()
            st.metric("Missing Values", missing)
        with col4:
            st.metric("Memory", f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

        st.markdown("---")

        # Preview
        st.markdown("### Data Preview")
        st.dataframe(df.head(100), use_container_width=True)

        # Column info
        with st.expander("📋 Column Information"):
            col_info = pd.DataFrame(
                {
                    "Column": df.columns,
                    "Type": df.dtypes.astype(str),
                    "Missing %": (df.isnull().sum() / len(df) * 100).round(2),
                    "Unique Values": df.nunique(),
                }
            )
            st.dataframe(col_info, use_container_width=True)

        # Download button
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Data as CSV",
            data=csv,
            file_name=f"data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )


# Data explorer page
def data_explorer_page():
    """Data explorer page"""
    st.markdown("## 🔍 Data Explorer")

    if not st.session_state.data_loaded or st.session_state.df is None:
        st.warning(
            "⚠️ No data loaded. Please upload a file in the Data Upload page first."
        )
        return

    df = st.session_state.df

    st.markdown(f"**Dataset Shape:** {df.shape[0]} rows × {df.shape[1]} columns")

    # Search
    st.markdown("---")
    st.markdown("### 🔎 Search")

    search_col = st.selectbox(
        "Select column to search", ["All columns"] + list(df.columns)
    )
    search_term = st.text_input("Search term", placeholder="Type to search...")

    if search_term:
        if search_col == "All columns":
            mask = (
                df.astype(str)
                .apply(lambda x: x.str.contains(search_term, case=False, na=False))
                .any(axis=1)
            )
        else:
            mask = (
                df[search_col]
                .astype(str)
                .str.contains(search_term, case=False, na=False)
            )
        filtered_df = df[mask]
        st.markdown(f"**Found {len(filtered_df)} matching rows**")
        st.dataframe(filtered_df, use_container_width=True)
    else:
        st.dataframe(df, use_container_width=True)

    # Sorting
    with st.expander("📊 Sort Data"):
        sort_col = st.selectbox("Sort by column", df.columns)
        sort_order = st.radio("Order", ["Ascending", "Descending"], horizontal=True)

        if st.button("Apply Sort"):
            ascending = sort_order == "Ascending"
            st.session_state.df = df.sort_values(by=sort_col, ascending=ascending)
            st.success("Data sorted successfully!")
            st.rerun()


# Visualizations page
def visualizations_page():
    """Visualizations page"""
    st.markdown("## 📈 Visualizations")

    if not st.session_state.data_loaded or st.session_state.df is None:
        st.warning(
            "⚠️ No data loaded. Please upload a file in the Data Upload page first."
        )
        return

    df = st.session_state.df
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    if not numeric_cols:
        st.warning("⚠️ No numeric columns found for visualization")
        return

    chart_type = st.selectbox(
        "Select chart type",
        [
            "Scatter Plot",
            "Line Chart",
            "Bar Chart",
            "Histogram",
            "Box Plot",
            "Correlation Heatmap",
        ],
    )

    st.markdown("---")

    if chart_type == "Scatter Plot" and len(numeric_cols) >= 2:
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("X-axis", numeric_cols)
        with col2:
            y_col = st.selectbox("Y-axis", numeric_cols)

        if st.button("Generate Scatter Plot", use_container_width=True):
            fig = px.scatter(
                df,
                x=x_col,
                y=y_col,
                title=f"{y_col} vs {x_col}",
                template="plotly_white",
            )
            st.plotly_chart(fig, use_container_width=True)

            # Correlation
            corr = df[x_col].corr(df[y_col])
            st.info(f"📊 Correlation between {x_col} and {y_col}: **{corr:.4f}**")

    elif chart_type == "Line Chart" and numeric_cols:
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("X-axis", df.columns)
        with col2:
            y_col = st.selectbox("Y-axis", numeric_cols)

        if st.button("Generate Line Chart", use_container_width=True):
            fig = px.line(
                df,
                x=x_col,
                y=y_col,
                title=f"{y_col} over {x_col}",
                template="plotly_white",
            )
            st.plotly_chart(fig, use_container_width=True)

    elif chart_type == "Bar Chart" and numeric_cols:
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("X-axis", df.columns)
        with col2:
            y_col = st.selectbox("Y-axis", numeric_cols)

        if st.button("Generate Bar Chart", use_container_width=True):
            fig = px.bar(
                df,
                x=x_col,
                y=y_col,
                title=f"Bar Chart: {y_col} by {x_col}",
                template="plotly_white",
            )
            st.plotly_chart(fig, use_container_width=True)

    elif chart_type == "Histogram" and numeric_cols:
        col1, col2 = st.columns(2)
        with col1:
            num_col = st.selectbox("Select column", numeric_cols)
        with col2:
            bins = st.slider("Number of bins", 5, 100, 30)

        if st.button("Generate Histogram", use_container_width=True):
            fig = px.histogram(
                df,
                x=num_col,
                nbins=bins,
                title=f"Distribution of {num_col}",
                template="plotly_white",
            )
            st.plotly_chart(fig, use_container_width=True)

            # Statistics
            st.markdown("**Distribution Statistics:**")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Mean", f"{df[num_col].mean():.2f}")
            with col2:
                st.metric("Median", f"{df[num_col].median():.2f}")
            with col3:
                st.metric("Std Dev", f"{df[num_col].std():.2f}")
            with col4:
                st.metric("Skewness", f"{df[num_col].skew():.2f}")

    elif chart_type == "Box Plot" and numeric_cols:
        col1, col2 = st.columns(2)
        with col1:
            y_col = st.selectbox("Numeric column", numeric_cols)
        with col2:
            x_col = st.selectbox(
                "Group by (optional)",
                ["None"] + df.select_dtypes(include=["object"]).columns.tolist(),
            )

        if st.button("Generate Box Plot", use_container_width=True):
            if x_col == "None":
                fig = px.box(
                    df, y=y_col, title=f"Box Plot of {y_col}", template="plotly_white"
                )
            else:
                fig = px.box(
                    df,
                    x=x_col,
                    y=y_col,
                    title=f"{y_col} by {x_col}",
                    template="plotly_white",
                )
            st.plotly_chart(fig, use_container_width=True)

            # Outlier detection
            Q1 = df[y_col].quantile(0.25)
            Q3 = df[y_col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = df[(df[y_col] < Q1 - 1.5 * IQR) | (df[y_col] > Q3 + 1.5 * IQR)]
            if len(outliers) > 0:
                st.warning(f"⚠️ Found {len(outliers)} outliers in {y_col}")

    elif chart_type == "Correlation Heatmap" and len(numeric_cols) >= 2:
        if st.button("Generate Correlation Heatmap", use_container_width=True):
            corr_matrix = df[numeric_cols].corr()
            fig = px.imshow(
                corr_matrix,
                text_auto=True,
                aspect="auto",
                title="Correlation Heatmap",
                color_continuous_scale="RdBu",
                template="plotly_white",
            )
            st.plotly_chart(fig, use_container_width=True)

            # Top correlations
            corr_pairs = []
            for i in range(len(corr_matrix.columns)):
                for j in range(i + 1, len(corr_matrix.columns)):
                    corr_pairs.append(
                        {
                            "Variables": f"{corr_matrix.columns[i]} & {corr_matrix.columns[j]}",
                            "Correlation": corr_matrix.iloc[i, j],
                        }
                    )
            corr_df = pd.DataFrame(corr_pairs).sort_values(
                "Correlation", key=abs, ascending=False
            )
            st.markdown("**Top 5 Correlations:**")
            st.dataframe(corr_df.head(5), use_container_width=True)


# Statistics page
def statistics_page():
    """Statistics page"""
    st.markdown("## 📊 Statistics")

    if not st.session_state.data_loaded or st.session_state.df is None:
        st.warning(
            "⚠️ No data loaded. Please upload a file in the Data Upload page first."
        )
        return

    df = st.session_state.df
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    if not numeric_cols:
        st.info("No numeric columns available for statistical analysis")
        return

    st.markdown("### Descriptive Statistics")
    st.dataframe(df[numeric_cols].describe(), use_container_width=True)

    # Additional statistics
    with st.expander("📊 Additional Statistics"):
        stats_df = pd.DataFrame(
            {
                "Column": numeric_cols,
                "Variance": [df[col].var() for col in numeric_cols],
                "Skewness": [df[col].skew() for col in numeric_cols],
                "Kurtosis": [df[col].kurtosis() for col in numeric_cols],
                "Range": [df[col].max() - df[col].min() for col in numeric_cols],
            }
        )
        st.dataframe(stats_df, use_container_width=True)


# Main
def main():
    """Main application entry point"""
    init_session_state()
    page = sidebar_navigation()

    if page == "🏠 Home":
        home_page()
    elif page == "📂 Data Upload":
        data_upload_page()
    elif page == "🔍 Data Explorer":
        data_explorer_page()
    elif page == "📈 Visualizations":
        visualizations_page()
    elif page == "📊 Statistics":
        statistics_page()


if __name__ == "__main__":
    main()
