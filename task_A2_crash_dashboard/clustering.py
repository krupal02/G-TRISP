import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import DBSCAN
import folium
from folium.plugins import HeatMap

def perform_dbscan(df, eps_km=1.0, min_samples=5):
    """
    Applies DBSCAN clustering on spatial coordinates to identify spatial clusters.
    eps_km: radius in kilometers.
    min_samples: minimum points to form a cluster.
    """
    if 'Latitude' not in df.columns or 'Longitude' not in df.columns:
        return df

    # Earth's radius in kilometers
    kms_per_radian = 6371.0088
    epsilon = eps_km / kms_per_radian

    # Extract coordinates in radians
    coords = np.radians(df[['Latitude', 'Longitude']])
    
    # Run DBSCAN
    db = DBSCAN(eps=epsilon, min_samples=min_samples, algorithm='ball_tree', metric='haversine')
    df['Cluster'] = db.fit_predict(coords)
    
    return df

def identify_blackspots(df, top_n=5, output_dir='outputs'):
    """
    Identifies blackspots from clustered data. 
    A blackspot is defined as a cluster with high accident frequency.
    Ignores noise points (Cluster == -1).
    """
    if 'Cluster' not in df.columns:
        return pd.DataFrame()

    os.makedirs(output_dir, exist_ok=True)
    
    # Filter out noise (-1)
    clusters = df[df['Cluster'] != -1]
    
    if clusters.empty:
        return pd.DataFrame()

    # Calculate cluster statistics
    cluster_stats = clusters.groupby('Cluster').agg(
        Accident_Count=('Accident_ID', 'count'),
        Center_Lat=('Latitude', 'mean'),
        Center_Lon=('Longitude', 'mean')
    ).reset_index()

    # Add severity counts if Severity column exists
    if 'Severity' in df.columns:
        severity_counts = clusters.groupby(['Cluster', 'Severity']).size().unstack(fill_value=0).reset_index()
        cluster_stats = pd.merge(cluster_stats, severity_counts, on='Cluster', how='left')

    # Sort to find top N blackspots by accident count
    blackspots = cluster_stats.sort_values(by='Accident_Count', ascending=False).head(top_n)
    
    # Save to CSV
    blackspots.to_csv(os.path.join(output_dir, 'blackspots.csv'), index=False)
    clusters.to_csv(os.path.join(output_dir, 'clusters.csv'), index=False)

    return blackspots

def generate_kde_plot(df, output_dir='outputs'):
    """
    Generates a static KDE plot (heatmap) of accident density and saves to outputs folder.
    Uses seaborn for KDE visualization.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    if 'Latitude' not in df.columns or 'Longitude' not in df.columns:
        return None

    plt.figure(figsize=(10, 8))
    sns.kdeplot(
        x=df['Longitude'], 
        y=df['Latitude'], 
        cmap="Reds", 
        fill=True, 
        bw_adjust=0.5,
        alpha=0.7
    )
    plt.scatter(df['Longitude'], df['Latitude'], c='black', s=2, alpha=0.3) # plot individual points
    plt.title('Kernel Density Estimation of Crash Locations')
    plt.xlabel('Longitude')
    plt.ylabel('Latitude')
    
    img_path = os.path.join(output_dir, 'kde_plot.png')
    plt.savefig(img_path, bbox_inches='tight', dpi=300)
    plt.close()
    return img_path

def create_folium_map(df, blackspots=None):
    """
    Creates an interactive map with cluster markers and a KDE heatmap layer.
    """
    if 'Latitude' not in df.columns or 'Longitude' not in df.columns or df.empty:
        return folium.Map(location=[21.1702, 72.8311], zoom_start=11) # default to Surat roughly

    # Center map based on mean coordinates
    center_lat = df['Latitude'].mean()
    center_lon = df['Longitude'].mean()
    
    m = folium.Map(location=[center_lat, center_lon], zoom_start=11, tiles='OpenStreetMap')

    # HeatMap layer (KDE overlay equivalent on interactive map)
    heat_data = [[row['Latitude'], row['Longitude']] for index, row in df.iterrows()]
    HeatMap(heat_data, radius=15, blur=10, min_opacity=0.3).add_to(m)

    # Highlight blackspots if available
    if blackspots is not None and not blackspots.empty:
        for index, row in blackspots.iterrows():
            folium.CircleMarker(
                location=[row['Center_Lat'], row['Center_Lon']],
                radius=10,
                popup=f"Blackspot Cluster {int(row['Cluster'])}<br>Accidents: {row['Accident_Count']}",
                color='darkred',
                fill=True,
                fill_color='red',
                fill_opacity=0.7
            ).add_to(m)

    return m
