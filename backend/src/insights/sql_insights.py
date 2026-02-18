import os
import sys

# --- METHOD 1: Path Fix ---
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
# ------------------------------------------

from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from utils.llm_client import get_llm
from dotenv import load_dotenv

load_dotenv()

def get_automated_insights(user_question):
    """
    Uses an AI SQL Agent to query the SQLite database.
    """
    # Path to your database file
    # Change this line:
    db_path = os.path.join(parent_dir, "..", "data", "database.db")
    
    if not os.path.exists(db_path):
        return f"⚠️ Error: Database not found at {db_path}"

    db = SQLDatabase.from_uri(f"sqlite:///{db_path}")
    llm = get_llm()

    # Create the SQL Agent
    agent_executor = create_sql_agent(
        llm, 
        db=db, 
        agent_type="tool-calling", # Updated for 2026 LangChain standards
        verbose=True
    )

    try:
        result = agent_executor.invoke({"input": user_question})
        return result["output"]
    except Exception as e:
        return f"Insight generation failed: {str(e)}"

if __name__ == "__main__":
    print("--- 📊 Business Insights Agent ---")
    query = "What are the total sales for this month?"
    print(get_automated_insights(query))