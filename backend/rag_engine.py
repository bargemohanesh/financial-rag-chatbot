"""
RAG Engine for Financial Document Chatbot
"""

import os
from typing import List, Dict, Any
from dotenv import load_dotenv

from langchain_anthropic import ChatAnthropic
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.prompts import ChatPromptTemplate
from langchain.schema.runnable import RunnablePassthrough
from langchain.schema.output_parser import StrOutputParser

load_dotenv()


class RAGEngine:
    def __init__(self, vector_store_path: str = "vector_store"):
        self.vector_store_path = vector_store_path
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.vector_store = self._load_vector_store()
        self.llm = self._initialize_llm()
        self.chain = self._create_chain()
    
    def _load_vector_store(self) -> FAISS:
        if not os.path.exists(self.vector_store_path):
            raise FileNotFoundError(f"Vector store not found. Run document_processor.py first.")
        return FAISS.load_local(self.vector_store_path, self.embeddings, allow_dangerous_deserialization=True)
    
    def _initialize_llm(self) -> ChatAnthropic:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found")
        return ChatAnthropic(model=os.getenv("CLAUDE_MODEL", "claude-3-7-sonnet-20250219"), anthropic_api_key=api_key, temperature=0, max_tokens=1024)
    
    def _create_chain(self):
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a helpful financial analyst assistant.
Answer questions using ONLY the provided context. Include specific numbers and cite sources.
If the context doesn't contain enough information, say so.

Context:
{context}"""),
            ("human", "{question}")
        ])
        
        retriever = self.vector_store.as_retriever(search_kwargs={"k": 5})
        
        def format_docs(docs):
            return "\n\n---\n\n".join([f"Source: {doc.metadata.get('source', 'Unknown')}\n{doc.page_content}" for doc in docs])
        
        return ({"context": retriever | format_docs, "question": RunnablePassthrough()} | prompt | self.llm | StrOutputParser())
    
    def query(self, question: str, k: int = 5) -> Dict[str, Any]:
        docs = self.vector_store.similarity_search(question, k=k)
        sources = list(set([doc.metadata.get("source", "Unknown") for doc in docs]))
        relevant_chunks = [{"content": doc.page_content[:500], "source": doc.metadata.get("source", "Unknown")} for doc in docs]
        answer = self.chain.invoke(question)
        return {"answer": answer, "sources": sources, "relevant_chunks": relevant_chunks}


if __name__ == "__main__":
    engine = RAGEngine()
    result = engine.query("What are the key highlights?")
    print(result["answer"])