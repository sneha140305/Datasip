"""
DataSip 2.0 - Main FastAPI Application
"""
import os
print(f"Current working directory: {os.getcwd()}")
print(f"Files in directory: {os.listdir('.')}")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import google.generativeai as genai

# Import config (this loads .env automatically)
from config import GEMINI_API_KEY, API_TITLE, API_VERSION, HOST, PORT

# Available models (updated to actual working models)
PREFERRED_MODELS = [
    'gemini-1.5-flash',
    'gemini-1.5-flash-latest',
    'gemini-1.5-pro',
    'gemini-1.5-pro-latest',
    'gemini-pro'
]

AVAILABLE_MODEL = None

# Configure Gemini
if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        print("\n🔍 Searching for available models...")
        
        # Get available models
        models = genai.list_models()
        available_models_map = {}
        
        for model in models:
            if 'generateContent' in model.supported_generation_methods:
                model_name = model.name.replace('models/', '')
                available_models_map[model_name] = model
        
        # Find best model
        for preferred in PREFERRED_MODELS:
            if preferred in available_models_map:
                AVAILABLE_MODEL = preferred
                print(f"✅ Using model: {AVAILABLE_MODEL}")
                break
        
        if not AVAILABLE_MODEL and available_models_map:
            AVAILABLE_MODEL = list(available_models_map.keys())[0]
            print(f"✅ Using fallback model: {AVAILABLE_MODEL}")
            
    except Exception as e:
        print(f"❌ Error configuring Gemini: {e}")
        print(f"   Check if your API key is valid")
else:
    print("❌ GEMINI_API_KEY not found!")
    print("   Create backend/.env with: GEMINI_API_KEY=your-key-here")

# Initialize FastAPI
app = FastAPI(
    title=API_TITLE,
    description="AI-Powered Learning Platform",
    version=API_VERSION
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class ChatRequest(BaseModel):
    message: str
    context: Optional[dict] = {}

class ChatResponse(BaseModel):
    response: str
    is_gemini: bool
    error: Optional[str] = None
    model_used: Optional[str] = None

# Root endpoint
@app.get("/")
def root():
    return {
        "message": "DataSip 2.0 API",
        "status": "running",
        "gemini_configured": bool(GEMINI_API_KEY and AVAILABLE_MODEL),
        "model": AVAILABLE_MODEL,
        "version": API_VERSION
    }

# Health check
@app.get("/api/v2/health")
def health():
    return {
        "status": "healthy",
        "gemini_configured": bool(GEMINI_API_KEY),
        "model_available": bool(AVAILABLE_MODEL),
        "model_name": AVAILABLE_MODEL,
        "timestamp": datetime.now().isoformat()
    }

# Chat endpoint
@app.post("/api/v2/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint"""
    
    if not GEMINI_API_KEY:
        return ChatResponse(
            response="⚠️ Gemini API key not configured. Check backend/.env file.",
            is_gemini=False,
            error="API key missing"
        )
    
    if not AVAILABLE_MODEL:
        return ChatResponse(
            response="⚠️ No Gemini model available.",
            is_gemini=False,
            error="No models available"
        )
    
    try:
        model = genai.GenerativeModel(AVAILABLE_MODEL)
        
        prompt = f"""You are DataSip, an AI educational assistant.

User question: {request.message}

Provide a clear, educational response that:
1. Directly answers the question
2. Uses simple language
3. Includes examples if helpful
4. Is encouraging and supportive

Use markdown formatting for better readability.

Response:"""
        
        response = model.generate_content(prompt)
        
        if response.text:
            return ChatResponse(
                response=response.text,
                is_gemini=True,
                model_used=AVAILABLE_MODEL
            )
        else:
            return ChatResponse(
                response="I couldn't generate a response. Please try again.",
                is_gemini=False,
                error="Empty response"
            )
            
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Chat error: {error_msg}")
        
        if "429" in error_msg or "quota" in error_msg.lower():
            return ChatResponse(
                response="⚠️ API quota exceeded. Please try again later.",
                is_gemini=False,
                error="Quota exceeded"
            )
        elif "expired" in error_msg.lower() or "invalid" in error_msg.lower():
            return ChatResponse(
                response="⚠️ API key is invalid or expired. Please get a new key from https://aistudio.google.com/app/apikey",
                is_gemini=False,
                error="Invalid API key"
            )
        
        return ChatResponse(
            response=f"An error occurred: {error_msg[:100]}",
            is_gemini=False,
            error=error_msg[:200]
        )

# Run server
if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*70)
    print("🚀 DataSip 2.0 Backend Starting")
    print("="*70)
    print(f"📡 Server: http://localhost:{PORT}")
    print(f"📚 Docs: http://localhost:{PORT}/docs")
    print(f"🔑 API Key: {'✅ Found' if GEMINI_API_KEY else '❌ Missing'}")
    print(f"🤖 Model: {AVAILABLE_MODEL or '❌ None'}")
    print(f"💬 Chat: POST /api/v2/chat")
    print(f"💚 Health: GET /api/v2/health")
    print("="*70 + "\n")
    
    uvicorn.run(app, host=HOST, port=PORT, log_level="info")
