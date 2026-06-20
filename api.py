from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from chat import Chat
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from pathlib import Path
from dotenv import load_dotenv  
load_dotenv(dotenv_path=Path('/Users/timothysmith/Desktop/chat_bot/.env'))

app = FastAPI(title = "Plutos API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=False
)


sessions: dict[str, Chat] = {}


class ProfileInput(BaseModel):
    session_id: str
    name: str 
    age: int
    income: dict
    expenses: dict
    habits: str
    goals: list

class Message(BaseModel):
    session_id: str
    message: str

@app.post("/profile")
def create_profile(data: ProfileInput):
    try:
        profile = {
            "name": data.name,
            "age": data.age,
            "income": data.income,
            "expenses": data.expenses,
            "habits": data.habits,
            "goals": data.goals
        }

        sessions[data.session_id] = Chat(user_profile=profile, goals=data.goals)
        return {"status": "Profile created successfully", "session_id": data.session_id}
    except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
def chat(data: Message):
    try:
        bot = sessions.get(data.session_id)
        if not bot:
            raise HTTPException(status_code=404, detail="Session not found")
        response = bot.chat(data.message)
        return {"response": response, "history": bot.get_history()}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/session/{session_id}")
def clear_session(session_id: str):
    sessions.pop(session_id, None)
    return {"status": "cleared"}

@app.get("/")
def serve_frontend():   
    return FileResponse("web_design.html") 