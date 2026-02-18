import os
import sys
from dotenv import load_dotenv

# --- PATH FIX: Ensures 'campaigns' and 'utils' are findable ---
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.dirname(current_dir) # This points to 'src'
if src_path not in sys.path:
    sys.path.insert(0, src_path)
# --------------------------------------------------------------------------

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from campaigns.crawler import scrape_url 

# Load API Key for the embedding model
load_dotenv()

def build_user_knowledge_base(user_id, urls):
    """
    Scrapes URLs and saves vectors to an isolated user directory.
    """
    if not os.getenv("GOOGLE_API_KEY"):
        return "❌ Error: GOOGLE_API_KEY missing in .env"

    # 1. Fetch and Clean Data using crawler.py
    docs = []
    for url in urls:
        # FIXED: Added user_id to match the updated crawler signature
        docs.extend(scrape_url(url, user_id=user_id)) 
    
    if not docs:
        return "❌ Failed: No content retrieved from URLs."

    # 2. Split into chunks for optimal retrieval
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = text_splitter.split_documents(docs)

    # 3. Initialize Embedding Model
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

    # 4. Define SaaS isolated path
    base_dir = os.path.dirname(src_path)
    user_db_path = os.path.join(base_dir, "data", user_id, "chroma_db")

    # 5. Save to ChromaDB
    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=user_db_path
    )
    
    return f"✅ Success: Knowledge base built for {user_id} at {user_db_path}"

if __name__ == "__main__":
    print("--- 🧠 Initializing SaaS Ingestion ---")
    test_urls = ["https://www.apple.com/iphone-16-pro/"]
    result = build_user_knowledge_base(user_id="test_user_123", urls=test_urls)
    print(result)