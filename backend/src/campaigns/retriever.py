import os
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

def get_relevant_context(query, k=3):
    """
    Retrieves the most relevant product info from the 3072-dimension vector store.
    """
    # MUST match ingestion model
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    
    # Load the local DB
    vector_db = Chroma(
        persist_directory="./data/chroma_db",
        embedding_function=embeddings
    )
    
    # Perform semantic search
    docs = vector_db.similarity_search(query, k=k)
    return "\n\n".join([doc.page_content for doc in docs])