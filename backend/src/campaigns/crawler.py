import os
from langchain_community.document_loaders import WebBaseLoader
from bs4 import BeautifulSoup

# Set identity to avoid 403 Forbidden errors
os.environ["USER_AGENT"] = "MarketMinds_Bot/1.0"

def scrape_url(url):
    """Fetches and cleans HTML into LangChain Documents."""
    try:
        loader = WebBaseLoader(url)
        docs = loader.load()
        
        for doc in docs:
            soup = BeautifulSoup(doc.page_content, "html.parser")
            # Remove noise: nav, footers, scripts
            for element in soup(["script", "style", "nav", "footer", "header"]):
                element.decompose()
            doc.page_content = soup.get_text(separator=' ', strip=True)
        return docs
    except Exception as e:
        print(f"Error crawling {url}: {e}")
        return []