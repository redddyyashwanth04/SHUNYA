import sqlite3
import pandas as pd
import os
import shutil

def seed_user_environment(user_id):
    """
    Simulates a 'SaaS Onboarding' by creating a private data locker 
    for a specific user and seeding it with demo data.
    """
    # 1. SETUP PATHS: Define where this specific user's data lives
    # Path logic: backend/data/{user_id}/
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    user_data_dir = os.path.join(base_dir, "data", user_id)
    
    print(f"--- 🚀 Seeding Environment for: {user_id} ---")

    # 2. ISOLATION: Create the directory if it doesn't exist
    if not os.path.exists(user_data_dir):
        os.makedirs(user_data_dir)
        print(f"📁 Created private locker: {user_data_dir}")
    else:
        print(f"ℹ️ Locker already exists. Refreshing data...")

    # 3. SEED SQL DATABASE (For Business Insights)
    db_path = os.path.join(user_data_dir, "database.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create a fresh table
    cursor.execute('DROP TABLE IF EXISTS sales')
    cursor.execute('''
        CREATE TABLE sales (
            id INTEGER PRIMARY KEY, 
            product TEXT, 
            revenue REAL, 
            industry TEXT, 
            date TEXT
        )
    ''')
    
    # Insert mock sales data
    sales_data = [
        (1, 'iPhone 16 Pro', 1200.00, 'Technology', '2026-02-18'),
        (2, 'iPhone 16 Pro', 2400.00, 'Finance', '2026-02-18'),
        (3, 'Vision Pro', 3500.00, 'Healthcare', '2026-02-17'),
        (4, 'MacBook M4', 1800.00, 'Technology', '2026-02-16')
    ]
    cursor.executemany("INSERT INTO sales VALUES (?, ?, ?, ?, ?)", sales_data)
    conn.commit()
    conn.close()
    print(f"✅ Seeded SQL Database: {db_path}")

    # 4. SEED LEADS CSV (For Lead Scoring)
    csv_path = os.path.join(user_data_dir, "leads.csv")
    leads_df = pd.DataFrame({
        'name': ['Global Tech Corp', 'Startup Ventures', 'FinEdge Solutions', 'HealthSync'],
        'engagement_score': [95, 45, 88, 30],
        'company_size_score': [100, 20, 75, 50],
        'last_contact': ['2026-02-01', '2026-02-10', '2026-02-15', '2026-01-20']
    })
    leads_df.to_csv(csv_path, index=False)
    print(f"✅ Seeded Leads CSV: {csv_path}")

    print(f"\n✨ SaaS Onboarding complete for {user_id}. Ready for analysis!")

if __name__ == "__main__":
    # You can change this ID to test multi-tenancy
    seed_user_environment("test_user_123")