import pandas as pd
import numpy as np

def clean_data(file_path):
    """
    Reads and cleans the crash dataset.
    Returns the cleaned DataFrame and a dictionary of summary statistics.
    """
    # 1. Load Data
    try:
        df_raw = pd.read_excel(file_path)
    except Exception as e:
        raise ValueError(f"Could not read the data file: {e}")

    stats = {
        'initial_rows': len(df_raw),
        'initial_cols': len(df_raw.columns),
        'initial_missing': df_raw.isnull().sum().sum(),
        'duplicates_removed': 0,
        'final_rows': 0,
        'final_missing': 0
    }

    df = df_raw.copy()

    # 2. Drop duplicates
    initial_len = len(df)
    df = df.drop_duplicates()
    stats['duplicates_removed'] = initial_len - len(df)

    # 3. Handle Missing Values & Inconsistent Column Types
    # Numeric columns: fill missing with median
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        if df[col].isnull().any():
            df[col] = df[col].fillna(df[col].median())

    # Categorical columns: fill missing with 'Unknown'
    cat_cols = df.select_dtypes(include=['object', 'category']).columns
    for col in cat_cols:
        if df[col].isnull().any():
            df[col] = df[col].fillna('Unknown')
    
    # Ensure Accident_DateTime is a datetime object
    if 'Accident_DateTime' in df.columns:
        df['Accident_DateTime'] = pd.to_datetime(df['Accident_DateTime'], errors='coerce')
        # Fill missing dates with the median date or a fallback
        if df['Accident_DateTime'].isnull().any():
            valid_dates = df['Accident_DateTime'].dropna()
            median_date = valid_dates.quantile(0.5, interpolation='nearest') if not valid_dates.empty else pd.Timestamp('2023-01-01')
            df['Accident_DateTime'] = df['Accident_DateTime'].fillna(median_date)

    # Convert coordinates to numeric if they are strings
    if 'Latitude' in df.columns:
        df['Latitude'] = pd.to_numeric(df['Latitude'], errors='coerce')
    if 'Longitude' in df.columns:
        df['Longitude'] = pd.to_numeric(df['Longitude'], errors='coerce')
    
    # Drop rows where coordinates are still missing
    if 'Latitude' in df.columns and 'Longitude' in df.columns:
        df = df.dropna(subset=['Latitude', 'Longitude'])

    stats['final_rows'] = len(df)
    stats['final_missing'] = df.isnull().sum().sum()

    return df, stats
