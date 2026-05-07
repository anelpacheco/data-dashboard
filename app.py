"""
Data Dashboard - Interactive Data Analysis Tool
Main application entry point
Author: Data Dashboard Team
Version: 1.0.0
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from datetime import datetime
import numpy as np
from utils.data_processing import *

# Page configuration - MUST BE THE FIRST STREAMLIT COMMAND
st.set_page_config(
    page_title="Data Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better UI
st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #424242;
        margin-top: 1rem;
        margin-bottom: 1rem;
    }
    .info-text {
        font-size: 1rem;
        color: #616161;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .warning-box {
        background-color: #fff3cd;
        color: #856404;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    </style>
""",
    unsafe_allow_html=True,
)


# Initialize session state to persist data
def init_session_state():
    """Initialize session state variables"""
    if "data_loaded" not in st.session_state:
        st.session_state.data_loaded = False
    if "df" not in st.session_state:
        st.session_state.df = None
    if "original_df" not in st.session_state:
        st.session_state.original_df = None
    if "cleaning_history" not in st.session_state:
        st.session_state.cleaning_history = []
    if "last_file_hash" not in st.session_state:
        st.session_state.last_file_hash = None


# Sidebar navigation
def sidebar_navigation():
    """Create sidebar navigation menu"""
    with st.sidebar:
        st.image(
            "https://img.icons8.com/color/96/000000/data-configuration.png", width=80
        )
        st.markdown("## 📊 Data Dashboard")
        st.markdown("---")

        page = st.radio(
            "Navigation",
            [
                "🏠 Home",
                "📂 Data Upload",
                "🔍 Data Explorer",
                "🧹 Data Cleaner",
                "📈 Visualizations",
                "📊 Statistics",
            ],
            index=0,
        )

        st.markdown("---")

        # Show data status in sidebar
        if st.session_state.data_loaded and st.session_state.df is not None:
            st.markdown("### 📈 Current Dataset")
            st.markdown(f"- Rows: {st.session_state.df.shape[0]:,}")
            st.markdown(f"- Columns: {st.session_state.df.shape[1]}")
            if hasattr(st.session_state, "file_name"):
                st.markdown(f"- File: `{st.session_state.file_name}`")

        st.markdown("---")
        st.markdown("### ℹ️ Info")
        st.markdown("Version: 1.0.0")
        st.markdown(f"Last updated: {datetime.now().strftime('%Y-%m-%d')}")

        return page


# Home page
def home_page():
    """Render home page"""
    st.markdown(
        '<h1 class="main-header">📊 Welcome to Data Dashboard</h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="info-text">Your Professional Interactive Data Analysis Tool</p>',
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("📂 Upload CSV", "Step 1", "Start here")
        st.write("Upload your CSV or Excel file to begin analysis")

    with col2:
        st.metric("🔍 Explore Data", "Step 2", "Preview and understand")
        st.write("View data structure, types, and basic info")

    with col3:
        st.metric("📊 Visualize", "Step 3", "Create insights")
        st.write("Generate interactive charts and plots")

    st.markdown("---")

    # Features section
    st.markdown("## ✨ Features")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📊 Data Processing")
        st.markdown("""
        - ✅ **CSV/Excel Upload** - Support for multiple formats
        - ✅ **Data Cleaning** - Handle missing values and duplicates
        - ✅ **Data Transformation** - Filter, sort, and modify columns
        - ✅ **Export Results** - Download cleaned datasets
        """)

    with col2:
        st.markdown("### 📈 Visualization & Analytics")
        st.markdown("""
        - ✅ **Interactive Charts** - Plotly visualizations
        - ✅ **Statistical Analysis** - Descriptive statistics
        - ✅ **Correlation Analysis** - Feature relationships
        - ✅ **Data Quality Reports** - Automated insights
        """)

    st.markdown("---")

    # Quick stats if data is loaded
    if st.session_state.data_loaded and st.session_state.df is not None:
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
            categorical_cols = df.select_dtypes(include=["object"]).shape[1]
            st.metric("Categorical Columns", categorical_cols)

    # Quick start guide
    with st.expander("🚀 Quick Start Guide"):
        st.markdown("""
        ### Getting Started
        
        1. **Upload your data**
           - Go to the **Data Upload** page
           - Upload a CSV or Excel file
           - Wait for automatic preview and validation
        
        2. **Explore your data**
           - Navigate to **Data Explorer** (Coming soon)
           - View data structure and statistics
           - Check for missing values
        
        3. **Clean your data**
           - Go to **Data Cleaner** (Coming soon)
           - Handle missing values
           - Remove duplicates
           - Filter and transform data
        
        4. **Visualize insights**
           - Navigate to **Visualizations** (Coming soon)
           - Create interactive charts
           - Explore relationships
        
        5. **Get statistics**
           - Go to **Statistics** (Coming soon)
           - View statistical summaries
           - Correlation analysis
        
        ### Tips
        - 💡 Your data is stored in session memory only (not saved to disk)
        - 💡 Use the reset button to revert to original data
        - 💡 Export cleaned data at any time
        """)
