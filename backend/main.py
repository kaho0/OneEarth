import os
from typing import Optional, Any

import markdown
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from cruelty_free_chatbot import CrueltyFreeChatbot

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

app = FastAPI(title="Cruelty-Free Shopping Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

chatbot: Optional[Any] = None

@app.on_event("startup")
async def on_startup() -> None:
    global chatbot
    if GEMINI_API_KEY:
        try:
            chatbot = CrueltyFreeChatbot(GEMINI_API_KEY)
        except Exception as e:
            chatbot = None
    else:
        chatbot = None

@app.get("/")
def read_root():
    return {"message": "Cruelty-Free Shopping Assistant API"}

@app.get("/health")
async def health() -> dict:
    return {"ok": True}

@app.post("/api/chatbot/query")
async def chatbot_query(request: dict):
    """Query the cruelty-free shopping chatbot"""
    if not chatbot:
        raise HTTPException(status_code=503, detail="Cruelty-free chatbot not available. Please check GEMINI_API_KEY configuration.")

    try:
        query = request.get("query", "").strip()
        if not query:
            raise HTTPException(status_code=400, detail="Query is required")

        answer_md = chatbot.answer_query(query)
        answer_html = markdown.markdown(answer_md, extensions=['extra'], output_format='html5')

        return {
            "answer_markdown": answer_md,
            "answer_html": answer_html,
            "query": query
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process query: {str(e)}")

@app.get("/api/chatbot/suggestions")
async def get_product_suggestions(category: Optional[str] = None, max_price: Optional[float] = None):
    """Get product suggestions based on filters"""
    if not chatbot:
        raise HTTPException(status_code=503, detail="Cruelty-free chatbot not available. Please check GEMINI_API_KEY configuration.")
    
    try:
        suggestions = chatbot.get_product_suggestions(category=category, max_price=max_price)
        return {"suggestions": suggestions, "filters": {"category": category, "max_price": max_price}}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get suggestions: {str(e)}")

@app.get("/api/chatbot/categories")
async def get_categories():
    """Get all available product categories"""
    if not chatbot:
        raise HTTPException(status_code=503, detail="Cruelty-free chatbot not available. Please check GEMINI_API_KEY configuration.")
    
    try:
        categories = set()
        for chunk in chatbot.chunks:
            categories.add(chunk['metadata']['Category'])
        
        return {"categories": sorted(list(categories))}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get categories: {str(e)}")

@app.get("/api/chatbot/status")
async def get_chatbot_status():
    """Get chatbot status and index information"""
    if not chatbot:
        raise HTTPException(status_code=503, detail="Cruelty-free chatbot not available. Please check GEMINI_API_KEY configuration.")
    
    try:
        return chatbot.get_status()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chatbot status: {str(e)}")

@app.post("/api/chatbot/chat")
async def chatbot_chat(request: dict):
    """Interactive chat endpoint for the cruelty-free shopping assistant"""
    if not chatbot:
        raise HTTPException(status_code=503, detail="Cruelty-free chatbot not available. Please check GEMINI_API_KEY configuration.")

    try:
        message = request.get("message", "").strip()
        if not message:
            raise HTTPException(status_code=400, detail="Message is required")

        answer_md = chatbot.answer_query(message)
        answer_html = markdown.markdown(answer_md, extensions=['extra'], output_format='html5')

        return {
            "response_markdown": answer_md,
            "response_html": answer_html,
            "message": message,
            "timestamp": "2024-01-01T00:00:00Z"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process chat message: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True) 