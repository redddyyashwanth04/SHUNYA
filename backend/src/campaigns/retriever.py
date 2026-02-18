import os
import sys
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# 1. Load environment variables from .env file
load_dotenv()

def get_relevant_context(query, user_id, k=3):
    """
    Finds relevant document chunks from a user-specific vector database.
    """
    
    # 2. Verify API Key exists before proceeding
    if not os.getenv("GOOGLE_API_KEY"):
        return "❌ Error: GOOGLE_API_KEY not found in environment."

    # 3. Initialize the 2026 stable embedding model
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    
    # 4. Define the isolated path for this specific user's data
    # This ensures User A's data remains private from User B
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    user_db_path = os.path.join(base_dir, "data", user_id, "chroma_db")
    
    # 5. Check if the user has onboarded their data
    if not os.path.exists(user_db_path):
        print(f"⚠️ No database found for user: {user_id}")
        return ""

    # 6. Load the user's private Vector DB
    try:
        vector_db = Chroma(
            persist_directory=user_db_path,
            embedding_function=embeddings
        )
        
        # 7. Perform semantic similarity search
        docs = vector_db.similarity_search(query, k=k)
        return "\n\n".join([doc.page_content for doc in docs])
        
    except Exception as e:
        print(f"❌ Retrieval error for user {user_id}: {str(e)}")
        return ""

if __name__ == "__main__":
    # Test Case: Ensure 'test_user_123' exists in your /data/ folder!
    print("--- 🔍 Testing SaaS Retriever ---")
    sample_context = get_relevant_context("iPhone battery life", user_id="test_user_123")
    print(sample_context if sample_context else "No context found or database missing.")