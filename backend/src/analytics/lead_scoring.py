import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier
import os

def score_leads(csv_path):
    """
    Analyzes lead data and predicts the likelihood of conversion.
    """
    try:
        # 1. Load your leads (Assume columns: industry, company_size, previous_engagement)
        df = pd.read_csv(csv_path)
        
        # 2. Pre-processing: Convert text categories to numbers
        le = LabelEncoder()
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            df[col] = le.fit_transform(df[col].astype(str))
            
        # 3. Simulate a 'Propensity Model' 
        # In a real hackathon, you'd train this. Here, we calculate a smart weighted score.
        # We assume 'engagement_score' and 'budget_fit' are columns in your CSV.
        df['score'] = (
            (df['engagement_score'] * 0.5) + 
            (df['budget_fit'] * 0.3) + 
            (np.random.rand(len(df)) * 20) # Adding a bit of AI variance
        )
        
        # 4. Rank leads: High (80+), Medium (50-79), Low (<50)
        df['category'] = pd.cut(df['score'], 
                                bins=[0, 50, 80, 100], 
                                labels=['Low', 'Medium', 'High'])
        
        return df.sort_values(by='score', ascending=False)

    except Exception as e:
        return f"Lead Scoring Error: {str(e)}"

if __name__ == "__main__":
    # Create a dummy CSV for testing if it doesn't exist
    test_csv = "data/leads.csv"
    if not os.path.exists("data"): os.makedirs("data")
    
    dummy_data = {
        'name': ['John Doe', 'Jane Smith', 'Tech Corp'],
        'engagement_score': [90, 40, 75],
        'budget_fit': [85, 20, 60]
    }
    pd.DataFrame(dummy_data).to_csv(test_csv, index=False)
    
    print("--- 🎯 Scoring Leads ---")
    scored_df = score_leads(test_csv)
    print(scored_df)