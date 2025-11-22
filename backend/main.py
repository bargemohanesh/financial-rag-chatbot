"""
FastAPI Backend for Financial Document RAG Chatbot
"""

import os
import time
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from rag_engine import RAGEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Financial Document Chatbot API",
    description="RAG-powered chatbot for financial document queries",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global RAG engine instance
rag_engine: Optional[RAGEngine] = None


# Pydantic models
class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    sources: List[str]
    processing_time: float
    timestamp: str
    relevant_chunks: Optional[List[Dict[str, Any]]] = None


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize RAG engine on startup"""
    global rag_engine
    try:
        logger.info("🚀 Initializing Financial Document Chatbot API...")
        rag_engine = RAGEngine()
        logger.info("✅ RAG Engine initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize RAG engine: {e}")
        rag_engine = None


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Financial Document Chatbot API is running" if rag_engine else "RAG engine not initialized",
        "timestamp": datetime.now().isoformat(),
        "engine_initialized": rag_engine is not None
    }


# Chat endpoint
@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process chat message and return response"""
    if not rag_engine:
        raise HTTPException(status_code=503, detail="RAG engine not initialized")
    
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        start_time = time.time()
        result = rag_engine.query(request.message, k=5)
        processing_time = time.time() - start_time
        
        return ChatResponse(
            response=result["answer"],
            sources=result["sources"],
            processing_time=round(processing_time, 2),
            timestamp=datetime.now().isoformat(),
            relevant_chunks=result.get("relevant_chunks", [])
        )
    
    except Exception as e:
        logger.error(f"Error processing chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Example queries endpoint
@app.get("/api/examples")
async def get_examples():
    """Return example queries"""
    return {
        "examples": [
            {"query": "What are the key financial highlights?", "description": "Key Highlights"},
            {"query": "What is the gross NPA ratio?", "description": "Gross NPA"},
            {"query": "What was the revenue growth this quarter?", "description": "Revenue Growth"},
            {"query": "What is the ROE percentage?", "description": "Return on Equity"},
            {"query": "How did AUM grow?", "description": "AUM Growth"}
        ],
        "message": "What are the key financial highlights?"
    }


# System info endpoint
@app.get("/api/system-info")
async def system_info():
    """Return system information"""
    return {
        "version": "1.0.0",
        "model": os.getenv("CLAUDE_MODEL", "claude-3-7-sonnet-20250219"),
        "engine_status": "initialized" if rag_engine else "not_initialized",
        "timestamp": datetime.now().isoformat()
    }


# Serve frontend files
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the main HTML page"""
    frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html")
    if os.path.exists(frontend_path):
        return FileResponse(frontend_path)
    return HTMLResponse(content="<h1>Financial Document Chatbot API</h1><p>Frontend not found.</p>")


@app.get("/style.css")
async def serve_css():
    """Serve CSS file"""
    css_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "style.css")
    if os.path.exists(css_path):
        return FileResponse(css_path, media_type="text/css")
    raise HTTPException(status_code=404, detail="CSS file not found")


@app.get("/script.js")
async def serve_js():
    """Serve JavaScript file"""
    js_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "script.js")
    if os.path.exists(js_path):
        return FileResponse(js_path, media_type="application/javascript")
    raise HTTPException(status_code=404, detail="JavaScript file not found")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)