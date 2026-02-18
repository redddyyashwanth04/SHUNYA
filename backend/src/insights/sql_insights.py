import os
import sys
from dotenv import load_dotenv

# --- SAAS PATH FIX: Ensures 'utils' and other packages are findable ---
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.dirname(current_dir) # Goes up to 'src' folder
if src_path not in sys.path:
    sys.path.insert(0, src_path)
# -------------------------------------------------------------------------------

from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from utils.llm_client import get_llm

# Load API keys from your .env file
load_dotenv()

def get_saas_business_insights(user_id, user_question):
    """
    Queries the private SQL database of a specific SaaS tenant.
    """
    # 1. Define the isolated path for this specific user's database
    base_dir = os.path.dirname(src_path) # Goes up to 'backend' root
    db_path = os.path.join(base_dir, "data", user_id, "database.db")
    
    if not os.path.exists(db_path):
        return f"⚠️ Error: No database found for user '{user_id}'. Please sync your data first."

    # 2. Connect to the user-specific SQLite file
    # URI format: sqlite:///path/to/file.db
    db = SQLDatabase.from_uri(f"sqlite:///{db_path}")
    
    # 3. Initialize the Gemini LLM
    llm = get_llm()
    if not llm:
        return "❌ Error: Could not initialize AI client."

    # 4. Create the SQL Agent to handle natural language queries
    agent_executor = create_sql_agent(
        llm, 
        db=db, 
        agent_type="tool-calling", 
        verbose=True
    )

    try:
        # Agent will read the schema and generate the SQL automatically
        result = agent_executor.invoke({"input": user_question})
        return result["output"]
    except Exception as e:
        return f"❌ Insight generation failed: {str(e)}"

if __name__ == "__main__":
    print("--- 📊 Testing SaaS Business Insights ---")
    
    # TEST: Ensure you have run seed_data.py for 'test_user_123' first!
    test_user = "test_user_123"
    test_query = "Which product generated the most revenue?"
    
    ans = get_saas_business_insights(test_user, test_query)
    print(f"\n[AI Answer]: {ans}")