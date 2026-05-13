import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_folium import st_folium
from pathlib import Path
import os
from data_cleaning import clean_data
from clustering import perform_dbscan, identify_blackspots, generate_kde_plot, create_folium_map
from PIL import Image

# Set up page configuration
st.set_page_config(page_title="G-TRISP Crash Data Dashboard", layout="wide")

# Determine data path robustly using pathlib
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR.parent / 'data' / 'accident_dummy_data.xlsx'
OUTPUT_DIR = BASE_DIR / 'outputs'

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

@st.cache_data
def load_and_clean_data(file_path):
    return clean_data(file_path)

st.title("🚦 G-TRISP Crash Data Analysis Dashboard")
st.markdown("""
Welcome to the G-TRISP Crash Data Dashboard! This interactive tool is designed to help you analyze road accident data. 
You can use the sidebar on the left to navigate through different sections, from basic data summaries to advanced spatial clustering and blackspot identification.
""")

# Load data
try:
    df, clean_stats = load_and_clean_data(DATA_PATH)
except Exception as e:
    st.error(f"Error loading data from {DATA_PATH}. Please ensure the file exists. Details: {e}")
    st.stop()

# Sidebar Navigation
st.sidebar.title("Navigation")
sections = [
    "1. Data Cleaning Overview",
    "2. Descriptive Analysis",
    "3. Crash Trend Analysis",
    "4. Spatial Analysis",
    "5. DBSCAN Clustering & Blackspots"
]
selection = st.sidebar.radio("Go to section:", sections)

# ---------------------------------------------------------
# 1. Data Cleaning Overview
# ---------------------------------------------------------
if selection == "1. Data Cleaning Overview":
    st.header("🧹 1. Data Cleaning Overview")
    st.markdown("""
    Before we analyze the data, we must clean it. Data cleaning handles missing information, removes exact duplicate records, and ensures that the formats (like dates or coordinates) are correct and ready for analysis.
    """)
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Before Cleaning")
        st.write(f"**Total Records:** {clean_stats['initial_rows']}")
        st.write(f"**Total Columns:** {clean_stats['initial_cols']}")
        st.write(f"**Missing Values:** {clean_stats['initial_missing']}")
        
    with col2:
        st.subheader("After Cleaning")
        st.write(f"**Total Records:** {clean_stats['final_rows']}")
        st.write(f"**Duplicates Removed:** {clean_stats['duplicates_removed']}")
        st.write(f"**Missing Values:** {clean_stats['final_missing']}")
    
    st.markdown("### Cleaned Data Preview")
    st.dataframe(df.head(10))

# ---------------------------------------------------------
# 2. Descriptive Analysis
# ---------------------------------------------------------
elif selection == "2. Descriptive Analysis":
    st.header("📊 2. Descriptive Analysis")
    st.markdown("This section provides a high-level overview of the crashes. Understand the distribution of accidents by severity, weather, and other key factors.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if 'Severity' in df.columns:
            st.subheader("Accidents by Severity")
            fig_sev = px.pie(df, names='Severity', hole=0.3, color_discrete_sequence=px.colors.sequential.RdBu)
            st.plotly_chart(fig_sev, use_container_width=True)
            
        if 'Weather_Condition' in df.columns:
            st.subheader("Accidents by Weather Condition")
            fig_weather = px.bar(df['Weather_Condition'].value_counts().reset_index(), 
                                 x='Weather_Condition', y='count',
                                 labels={'count': 'Number of Accidents', 'Weather_Condition': 'Weather'},
                                 color='count', color_continuous_scale='Viridis')
            st.plotly_chart(fig_weather, use_container_width=True)

    with col2:
        if 'Collision_Type' in df.columns:
            st.subheader("Accidents by Collision Type")
            fig_col = px.bar(df['Collision_Type'].value_counts().reset_index().head(10), 
                             x='count', y='Collision_Type', orientation='h',
                             labels={'count': 'Number of Accidents', 'Collision_Type': 'Collision Type'})
            st.plotly_chart(fig_col, use_container_width=True)
            
        if 'Road_Classification' in df.columns:
            st.subheader("Accidents by Road Classification")
            fig_road = px.pie(df, names='Road_Classification', hole=0.3)
            st.plotly_chart(fig_road, use_container_width=True)
            
    st.subheader("Summary Statistics (Numeric Fields)")
    st.dataframe(df.describe())

# ---------------------------------------------------------
# 3. Crash Trend Analysis
# ---------------------------------------------------------
elif selection == "3. Crash Trend Analysis":
    st.header("📈 3. Crash Trend Analysis")
    st.markdown("Explore how the number of accidents changes over time. Understanding temporal trends can help in deploying resources at the right times.")
    
    if 'Accident_DateTime' in df.columns:
        df['MonthYear'] = df['Accident_DateTime'].dt.to_period('M').astype(str)
        df['Hour'] = df['Accident_DateTime'].dt.hour
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Accident Trends Over Time")
            trend_df = df.groupby('MonthYear').size().reset_index(name='Count')
            # Sort chronologically
            trend_df = trend_df.sort_values('MonthYear')
            fig_trend = px.line(trend_df, x='MonthYear', y='Count', markers=True,
                                labels={'MonthYear': 'Month', 'Count': 'Number of Accidents'})
            st.plotly_chart(fig_trend, use_container_width=True)
            
        with col2:
            st.subheader("Accidents by Time of Day")
            hour_df = df.groupby('Hour').size().reset_index(name='Count')
            fig_hour = px.bar(hour_df, x='Hour', y='Count', 
                              labels={'Hour': 'Hour of Day (24H)', 'Count': 'Number of Accidents'},
                              color='Count', color_continuous_scale='Reds')
            fig_hour.update_xaxes(tickmode='linear', tick0=0, dtick=1)
            st.plotly_chart(fig_hour, use_container_width=True)
    else:
        st.warning("No valid 'Accident_DateTime' column found for trend analysis.")

# ---------------------------------------------------------
# 4. Spatial Analysis
# ---------------------------------------------------------
elif selection == "4. Spatial Analysis":
    st.header("🗺️ 4. Spatial Analysis")
    st.markdown("Visualize where accidents are happening on the map. This helps in identifying corridors or areas with high crash frequencies.")
    
    if 'Latitude' in df.columns and 'Longitude' in df.columns:
        st.subheader("Accident Locations Map")
        # Create a simple folium map without KDE or Blackspots for general overview
        m = create_folium_map(df)
        st_folium(m, width=1000, height=500)
    else:
        st.warning("Spatial data (Latitude/Longitude) is missing. Cannot perform spatial analysis.")

# ---------------------------------------------------------
# 5. DBSCAN Clustering & Blackspots
# ---------------------------------------------------------
elif selection == "5. DBSCAN Clustering & Blackspots":
    st.header("🎯 5. DBSCAN Clustering & Blackspot Identification")
    st.markdown("""
    **DBSCAN** (Density-Based Spatial Clustering of Applications with Noise) groups together points that are closely packed together (clusters) and marks points that lie alone as noise.
    We use this to scientifically define **Blackspots**—areas with an exceptionally high concentration of accidents.
    """)
    
    if 'Latitude' in df.columns and 'Longitude' in df.columns:
        # Sidebar controls for DBSCAN
        st.sidebar.markdown("---")
        st.sidebar.subheader("Clustering Parameters")
        eps_km = st.sidebar.slider("Cluster Radius (km) [Epsilon]", min_value=1.0, max_value=50.0, value=10.0, step=1.0)
        min_samples = st.sidebar.slider("Min Accidents per Cluster", min_value=2, max_value=20, value=5, step=1)
        top_n_blackspots = st.sidebar.slider("Top N Blackspots to Highlight", min_value=1, max_value=20, value=5, step=1)
        
        with st.spinner("Performing Clustering and KDE mapping..."):
            # 1. Run DBSCAN
            clustered_df = perform_dbscan(df.copy(), eps_km=eps_km, min_samples=min_samples)
            
            # 2. Identify Blackspots
            blackspots = identify_blackspots(clustered_df, top_n=top_n_blackspots, output_dir=OUTPUT_DIR)
            
            # 3. Generate KDE Plot
            kde_img_path = generate_kde_plot(clustered_df, output_dir=OUTPUT_DIR)
            
        st.success("Clustering complete! Outputs saved to the 'outputs/' folder.")
        
        # Display Interactive Map with Heatmap and Blackspots
        st.subheader("Interactive Map: Density Heatmap & Blackspot Clusters")
        m_cluster = create_folium_map(clustered_df, blackspots=blackspots)
        st_folium(m_cluster, width=1000, height=500)
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader(f"Top {top_n_blackspots} Blackspots Identified")
            if not blackspots.empty:
                st.dataframe(blackspots)
            else:
                st.write("No distinct clusters formed with the current parameters.")
                
        with col2:
            st.subheader("Static KDE Plot (Heatmap)")
            if kde_img_path and os.path.exists(kde_img_path):
                img = Image.open(kde_img_path)
                st.image(img, caption="Kernel Density Estimation of Accident Locations", use_container_width=True)
    else:
        st.warning("Spatial data (Latitude/Longitude) is missing. Cannot perform clustering.")
