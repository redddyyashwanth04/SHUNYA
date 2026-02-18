import os
import sys
from dotenv import load_dotenv

# 1. Load the .env file FIRST
load_dotenv()

# 2. Set fallback if not in .env to silence the warning
if not os.environ.get("USER_AGENT"):
    os.environ["USER_AGENT"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0 Safari/537.36"

# Now import LangChain components
from langchain_community.document_loaders import WebBaseLoader
from bs4 import BeautifulSoup

def scrape_url(url, user_id):
    """
    SaaS-ready crawler that handles identity and isolation.
    """
    try:
        print(f"🌐 [User: {user_id}] Crawling: {url}")
        loader = WebBaseLoader(url)
        docs = loader.load()
        
        for doc in docs:
            # Tag metadata with User ID for SaaS isolation
            doc.metadata['user_id'] = user_id
            
            # Clean HTML to extract pure text
            soup = BeautifulSoup(doc.page_content, "html.parser")
            for element in soup(["script", "style", "nav", "footer"]):
                element.decompose()
            doc.page_content = soup.get_text(separator=' ', strip=True)
            
        return docs
    except Exception as e:
        print(f"❌ Crawl failed for {user_id}: {str(e)}")
        return []

if __name__ == "__main__":
    # Test execution
    print(scrape_url("https://www.apple.com/iphone-16-pro/", user_id="test_user_123"))