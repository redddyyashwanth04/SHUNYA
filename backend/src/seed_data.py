import sqlite3
import pandas as pd
import os

# Define the absolute path to the data directory
# This ensures files are created in 'backend/data/' regardless of where you run the script from
data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
if not os.path.exists(data_dir):
    os.makedirs(data_dir)

def seed_all():
    # 1. Create SQLite Database for Business Insights
    db_path = os.path.join(data_dir, "database.db")
    
    # Remove existing database if it exists to start fresh with the correct columns
    if os.path.exists(db_path):
        os.remove(db_path)
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # FIXED: Added 'date' to the column definitions
    cursor.execute('''
        CREATE TABLE sales (
            id INTEGER, 
            product TEXT, 
            revenue REAL, 
            industry TEXT, 
            date TEXT
        )
    ''')
    
    # These are 5 values, matching the 5 columns above
    sample_data = [
        (1, 'iPhone 16 Pro', 1200.00, 'Technology', '2026-02-15'),
        (2, 'iPhone 16 Pro', 2400.00, 'Finance', '2026-02-16'),
        (3, 'Vision Pro', 3500.00, 'Retail', '2026-02-17')
    ]
    
    cursor.executemany("INSERT INTO sales VALUES (?, ?, ?, ?, ?)", sample_data)
    
    conn.commit()
    conn.close()
    print(f"✅ Created {db_path} with correct 5-column schema.")

    # 2. Create CSV for Lead Scoring
    csv_path = os.path.join(data_dir, "leads.csv")
    df = pd.DataFrame({
        'name': ['John Doe', 'Jane Smith', 'Acme Corp'],
        'engagement_score': [85, 40, 95],
        'company_size_score': [90, 30, 100]
    })
    df.to_csv(csv_path, index=False)
    print(f"✅ Created {csv_path} with sample leads.")

if __name__ == "__main__":
    seed_all()