import langchain
import chromadb
import pydantic
import numpy as np
from langchain_google_genai import ChatGoogleGenerativeAI

print(f"✅ LangChain version: {langchain.__version__}")
print(f"✅ ChromaDB version: {chromadb.__version__}")
print(f"✅ NumPy version: {np.__version__}")

try:
    # Test if Pydantic and LangChain are compatible
    from langchain_core.messages import HumanMessage
    print("✅ Pydantic/LangChain handshake successful!")
except Exception as e:
    print(f"❌ Handshake failed: {e}")