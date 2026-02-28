import pandas as pd
from database import forensic_logs_collection
from datetime import datetime
import os
import io

def get_csv_data():
    """
    Fetch all forensic logs and return as CSV string
    """
    try:
        # Fetch all logs from MongoDB
        logs = list(forensic_logs_collection.find({}, {"_id": 0}).sort("timestamp", -1))
        
        if not logs:
            raise Exception("No logs available to export")
        
        # Convert to DataFrame
        df = pd.DataFrame(logs)
        
        # Ensure proper column ordering
        preferred_columns = ['timestamp', 'attack_type', 'hashed_ip', 'url', 'payload']
        existing_columns = [col for col in preferred_columns if col in df.columns]
        other_columns = [col for col in df.columns if col not in existing_columns]
        columns_order = existing_columns + other_columns
        df = df[columns_order]
        
        # Format timestamp if present
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
        
        # Create CSV in memory
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)
        
        return csv_buffer.getvalue(), len(df)
        
    except Exception as e:
        raise Exception(f"CSV export error: {str(e)}")

def export_to_csv_file():
    """
    Export logs to CSV file and save to exports folder
    (for local backup)
    """
    try:
        csv_content, row_count = get_csv_data()
        
        # Create exports directory if it doesn't exist
        os.makedirs("exports", exist_ok=True)
        
        # Save to file
        filename = f"exports/forensic_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        
        return {
            "status": "success",
            "file": filename,
            "rows": row_count
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
