"""
Utility functions for data processing using Pandas.
"""
import pandas as pd
from io import StringIO


def process_csv(file_path=None, file_content=None):
    """
    Process a CSV file and return summary statistics.
    
    Args:
        file_path: Path to the CSV file
        file_content: File content as string (alternative to file_path)
    
    Returns:
        tuple: (summary_dict, records_list)
    """
    if file_path:
        df = pd.read_csv(file_path)
    elif file_content:
        df = pd.read_csv(StringIO(file_content))
    else:
        raise ValueError("Either file_path or file_content must be provided")
    
    # Standardize column names (strip whitespace and convert to lowercase for matching)
    df.columns = df.columns.str.strip()
    
    # Calculate summary statistics
    summary = {
        "total_equipment": int(df.shape[0]),
        "columns": list(df.columns),
    }
    
    # Calculate averages for numeric columns (handle potential missing columns)
    numeric_columns = ['Flowrate', 'Pressure', 'Temperature']
    
    for col in numeric_columns:
        if col in df.columns:
            summary[f"avg_{col.lower()}"] = round(float(df[col].mean()), 2)
            summary[f"min_{col.lower()}"] = round(float(df[col].min()), 2)
            summary[f"max_{col.lower()}"] = round(float(df[col].max()), 2)
    
    # Equipment type distribution
    if 'Type' in df.columns:
        type_counts = df['Type'].value_counts().to_dict()
        summary["type_distribution"] = {str(k): int(v) for k, v in type_counts.items()}
    
    # Equipment name list
    if 'Equipment Name' in df.columns:
        summary["equipment_names"] = df['Equipment Name'].tolist()
    
    # Convert dataframe to records
    records = df.to_dict(orient='records')
    
    return summary, records


def get_equipment_stats_by_type(file_path):
    """
    Get detailed statistics grouped by equipment type.
    """
    df = pd.read_csv(file_path)
    df.columns = df.columns.str.strip()
    
    if 'Type' not in df.columns:
        return {}
    
    stats = {}
    for equipment_type in df['Type'].unique():
        type_df = df[df['Type'] == equipment_type]
        stats[equipment_type] = {
            'count': int(len(type_df)),
            'avg_flowrate': round(float(type_df['Flowrate'].mean()), 2) if 'Flowrate' in df.columns else None,
            'avg_pressure': round(float(type_df['Pressure'].mean()), 2) if 'Pressure' in df.columns else None,
            'avg_temperature': round(float(type_df['Temperature'].mean()), 2) if 'Temperature' in df.columns else None,
        }
    
    return stats
