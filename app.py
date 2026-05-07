"""
Data Dashboard - Interactive Data Analysis Tool
Main application entry point
Author: [Tu Nombre]
Version: 1.0.0
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from datetime import datetime
import numpy as np

# Page configuration - MUST BE THE FIRST STREAMLIT COMMAND
st.set_page_config(
    page_title="Data Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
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
    </style>
""", unsafe_allow_html=True)

# Initialize session state to persist data
def init_session_state():
    """Initialize session state variables"""
    if 'data_loaded' not in st.session_state:
        st.session_state.data_loaded = False
    if 'df' not in st.session_state:
        st.session_state.df = None
    if 'original_df' not in st.session_state:
        st.session_state.original_df = None

# Sidebar navigation
def sidebar_navigation():
    """Create sidebar navigation menu"""
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/data-configuration.png", width=80)
        st.markdown("## 📊 Data Dashboard")
        st.markdown("---")
        
        page = st.radio(
            "Navigation",
            ["🏠 Home", "📂 Data Upload", "🔍 Data Explorer", 
             "🧹 Data Cleaner", "📈 Visualizations", "📊 Statistics"],
            index=0
        )
        
        st.markdown("---")
        st.markdown("### ℹ️ Info")
        st.markdown("Version: 1.0.0")
        st.markdown(f"Last updated: {datetime.now().strftime('%Y-%m-%d')}")
        
        return page

# Home page
def home_page():
    """Render home page"""
    st.markdown('<h1 class="main-header">📊 Welcome to Data Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p class="info-text">Your Professional Interactive Data Analysis Tool</p>', unsafe_allow_html=True)
    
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
    
    # Features section
    st.markdown("## ✨ Features")
    
    features = {
        "Data Upload": "Support for CSV, Excel, and other formats",
        "Data Cleaning": "Handle missing values, duplicates, and outliers",
        "Interactive Visualizations": "Dynamic charts with Plotly",
        "Statistical Analysis": "Descriptive stats and correlation matrices",
        "Export Results": "Download cleaned data and reports"
    }
    
    for feature, description in features.items():
        st.markdown(f"**{feature}**: {description}")
    
    st.markdown("---")
    
    # Quick start guide
    with st.expander("🚀 Quick Start Guide"):
        st.markdown("""
        1. Go to **Data Upload** page
        2. Upload your CSV file
        3. Explore your data in **Data Explorer**
        4. Clean your data in **Data Cleaner**
        5. Create visualizations in **Visualizations**
        6. Get insights in **Statistics**
        """)

# Placeholder functions for other pages (to be implemented)
def data_upload_page():
    """Data upload page - to be implemented in Phase 3"""
    st.markdown('<h2 class="sub-header">📂 Data Upload</h2>', unsafe_allow_html=True)
    st.info("📌 Feature coming soon: Upload and load your CSV files")
    st.write("*This section will allow you to upload CSV files and preview your data*")

def data_explorer_page():
    """Data explorer page - to be implemented in Phase 3"""
    st.markdown('<h2 class="sub-header">🔍 Data Explorer</h2>', unsafe_allow_html=True)
    st.info("📌 Feature coming soon: Explore your data structure")
    st.write("*This section will show data preview, info, and summary statistics*")

def data_cleaner_page():
    """Data cleaner page - to be implemented in Phase 4"""
    st.markdown('<h2 class="sub-header">🧹 Data Cleaner</h2>', unsafe_allow_html=True)
    st.info("📌 Feature coming soon: Clean and preprocess your data")
    st.write("*This section will help you handle missing values, duplicates, etc.*")

def visualizations_page():
    """Visualizations page - to be implemented in Phase 5"""
    st.markdown('<h2 class="sub-header">📈 Visualizations</h2>', unsafe_allow_html=True)
    st.info("📌 Feature coming soon: Create dynamic visualizations")
    st.write("*This section will generate interactive charts and graphs*")

def statistics_page():
    """Statistics page - to be implemented in Phase 7"""
    st.markdown('<h2 class="sub-header">📊 Statistics</h2>', unsafe_allow_html=True)
    st.info("📌 Feature coming soon: Statistical analysis")
    st.write("*This section will provide statistical insights about your data*")

# Main app logic
def main():
    """Main application entry point"""
    
    # Initialize session state
    init_session_state()
    
    # Sidebar navigation
    page = sidebar_navigation()
    
    # Page routing
    if page == "🏠 Home":
        home_page()
    elif page == "📂 Data Upload":
        data_upload_page()
    elif page == "🔍 Data Explorer":
        data_explorer_page()
    elif page == "🧹 Data Cleaner":
        data_cleaner_page()
    elif page == "📈 Visualizations":
        visualizations_page()
    elif page == "📊 Statistics":
        statistics_page()

if __name__ == "__main__":
    main()