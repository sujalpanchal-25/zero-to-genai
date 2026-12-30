from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi import FastAPI
from pydantic import BaseModel
from uuid import uuid4
from google import genai
from dotenv import load_dotenv
import os
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary conversation storage
chat_history = {}


class ChatRequest(BaseModel):
    session_id: str | None = None
    message: str

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.post("/chat")
def chat(request: ChatRequest):

    # Create session if not available
    session_id = request.session_id or str(uuid4())

    # Get previous history
    if session_id not in chat_history:
        chat_history[session_id] = []

    history = chat_history[session_id]

    # Prepare Gemini contents
    contents = []

    for msg in history:
        contents.append({
            "role": msg["role"],
            "parts": [{"text": msg["content"]}]
        })

    # Add current user message
    contents.append({
        "role": "user",
        "parts": [{"text": request.message}]
    })

    # Gemini API call
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=contents
    )

    ai_response = response.text

    # Save conversation in backend
    history.append({
        "role": "user",
        "content": request.message
    })

    history.append({
        "role": "model",
        "content": ai_response
    })

    return {
        "session_id": session_id,
        "reply": ai_response
    }
    
    
app.mount("/static", StaticFiles(directory="static"), name="static")