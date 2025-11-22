"""
Document Processor for Financial RAG Chatbot
"""

import os
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings


def process_documents(pdf_directory: str = "KB", vector_store_path: str = "vector_store", chunk_size: int = 500, chunk_overlap: int = 50):
    print(f"Loading PDFs from {pdf_directory}...")
    
    if not os.path.exists(pdf_directory):
        raise FileNotFoundError(f"PDF directory not found: {pdf_directory}")
    
    loader = PyPDFDirectoryLoader(pdf_directory)
    documents = loader.load()
    
    if not documents:
        raise ValueError("No PDF documents found")
    
    print(f"Loaded {len(documents)} pages")
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = text_splitter.split_documents(documents)
    print(f"Created {len(chunks)} chunks")
    
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vector_store = FAISS.from_documents(chunks, embeddings)
    vector_store.save_local(vector_store_path)
    
    print(f"✅ Vector store saved to {vector_store_path}")
    return vector_store


if __name__ == "__main__":
    process_documents()