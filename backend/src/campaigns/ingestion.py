import os
from dotenv import load_dotenv
from langchain_community.document_loaders import WebBaseLoader, PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# 1. Resolve USER_AGENT warning
os.environ["USER_AGENT"] = "MarketMinds_RAG_Bot/1.0"

load_dotenv()

def build_knowledge_base(urls=None, pdf_dir="./data/documents"):
    """
    Ingests and vectorizes company data using the 2026 stable Gemini model.
    """
    docs = []
    
    # Load Web Content
    if urls:
        loader = WebBaseLoader(urls)
        docs.extend(loader.load())
        
    # Load Local PDFs
    if os.path.exists(pdf_dir):
        pdf_loader = PyPDFDirectoryLoader(pdf_dir)
        docs.extend(pdf_loader.load())

    if not docs:
        return "⚠️ No documents found. Please check your URLs or data/documents folder."

    # 2. Smart Chunking (1000 chars is ideal for marketing copy)
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = text_splitter.split_documents(docs)

    # 3. Use the NEW 2026 stable embedding model
    # Note: this model uses 3072 dimensions for higher accuracy.
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

    # 4. Create and persist the Vector DB
    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory="./data/chroma_db"
    )
    return f"✅ Success! Ingested {len(chunks)} chunks into ChromaDB."

if __name__ == "__main__":
    # Test with a live URL
    test_urls = ["https://www.apple.com/iphone-16-pro/"]
    print(build_knowledge_base(urls=test_urls))