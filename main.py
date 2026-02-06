from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from eliza_engine import ElizaWebsiteEngine

app = FastAPI()
engine = ElizaWebsiteEngine()

# All files live next to main.py (no static folder)
ROOT = Path(__file__).resolve().parent

STATIC_FILES = {
    "logo.png", "logo2.png", "logo3.png",
    "mouse qu.png", "mouse-cursor.png", "mouse-qu-cursor.png", "mouse.png",
    "prof image.jpg",
}

class UserInput(BaseModel):
    text: str

# 1. THE STARTING POINT: This makes the user land on the Portal
@app.get("/")
async def get_portal():
    return FileResponse(ROOT / "index.html")

# 2. THE CHAT MODULE: Only accessible via the menu link
@app.get("/chat-page")
async def get_chat():
    return FileResponse(ROOT / "portal.html")

# API Logic
@app.post("/chat")
async def chat(input_data: UserInput):
    reply = engine.get_eliza_response(input_data.text)
    return {"reply": reply, "phase": engine.phase, "terminated": engine.is_terminated}

@app.post("/reset")
async def reset():
    engine.reset()
    return {"status": "reset"}

# Serve images/assets from project root (whitelist only)
@app.get("/{filename:path}")
async def serve_static(filename: str):
    if ".." in filename or "\\" in filename:
        raise HTTPException(status_code=404)
    base = filename.split("/")[-1] if "/" in filename else filename
    if base in STATIC_FILES:
        path = ROOT / base
        if not path.is_file():
            raise HTTPException(status_code=404)
        return FileResponse(path)
    raise HTTPException(status_code=404)