# G-TRISP Crash Data Dashboard (Task A2)

This directory contains the source code for the Streamlit-based Crash Data Analysis Dashboard, built for the G-TRISP project at SVNIT Surat.

## Overview

The dashboard provides an interactive, non-technical interface to explore, clean, and analyze road accident data. It utilizes advanced spatial clustering techniques to scientifically identify "blackspots" where accidents occur most frequently.

## Tech Stack
- **Python 3.8+**
- **Streamlit**: Web dashboard framework
- **Pandas & NumPy**: Data manipulation and cleaning
- **Plotly & Seaborn**: Interactive charts and static plots
- **Folium & Streamlit-Folium**: Interactive maps
- **Scikit-learn**: DBSCAN clustering

## How to Run

1. Make sure you have the required dataset at `../data/accident_dummy_data.xlsx`.
2. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```
4. A browser window will automatically open with the dashboard at `http://localhost:8501`.

## Project Structure

- `app.py`: The main Streamlit dashboard application.
- `data_cleaning.py`: Contains the logic for handling missing values, standardizing column types, and dropping duplicates.
- `clustering.py`: Contains the spatial analysis logic including DBSCAN clustering, KDE plot generation, and blackspot identification.
- `outputs/`: A directory generated at runtime containing:
  - `clusters.csv`: The full spatial dataset with assigned DBSCAN cluster labels.
  - `blackspots.csv`: The list of identified blackspot locations.
  - `kde_plot.png`: A static image of the Kernel Density Estimation (KDE) plot.

## Dashboard Sections

1. **Data Cleaning Overview**: Displays the before-and-after summary of data quality, showing how many missing values were imputed and how many duplicates were removed.
2. **Descriptive Analysis**: Provides summary charts and statistics for numeric fields, accident severity, weather conditions, collision types, etc.
3. **Crash Trend Analysis**: Plots the temporal trends of crashes over months and times of day to find seasonal and hourly patterns.
4. **Spatial Analysis**: A base interactive map to visualize raw crash locations using latitude and longitude coordinates.
5. **DBSCAN Clustering & Blackspots**: Runs the DBSCAN clustering algorithm to group nearby crashes and dynamically identifies blackspots based on your selected parameters.

## How Blackspots are Defined

In this dashboard, **Blackspots** are defined using the **DBSCAN (Density-Based Spatial Clustering of Applications with Noise)** algorithm:
1. **Clustering**: We group crash points into "clusters" if they fall within a specified radius (`Epsilon`, configurable in the sidebar, default 1.0 km) and meet a minimum count threshold (`Min Accidents`, default 5).
2. **Noise Removal**: Isolated crashes that do not belong to any cluster are labeled as noise (Cluster = -1) and are ignored.
3. **Blackspot Identification**: A cluster is defined as a blackspot based on its total accident frequency. The application ranks the clusters by the total number of crashes and highlights the Top-N clusters as distinct blackspots on the interactive map. The stats for these blackspots (size and breakdown of severity) are shown in a table and exported to `outputs/blackspots.csv`.
