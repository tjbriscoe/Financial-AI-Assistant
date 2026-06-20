
from agent import root_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from dotenv import load_dotenv
from pathlib import Path
import asyncio

load_dotenv(dotenv_path=Path('/Users/timothysmith/Desktop/chat_bot/.env'))

PROJECT_ID =  "project-bf2df0cd-ffe2-4edb-835"
LOCATION   = "us-central1"
AGENT_ID   = "1780952343281"


session_service = InMemorySessionService()

class Chat:

    def __init__(self, user_profile: dict, goals: list):
        self.user_profile = user_profile
        self.goals        = goals
        self.history      = []
        self.runner       = Runner(
            agent=root_agent,
            app_name="plutos",
            session_service=session_service
        )
        self.session = asyncio.run(
            session_service.create_session(
                app_name="plutos",
                user_id="plutos_user"
            )
        )

    def _build_context(self) -> str:
        p = self.user_profile
        total_income   = sum(p.get("income", {}).values())
        total_expenses = sum(p.get("expenses", {}).values())
        goals = "\n".join([
            f"- {g['horizon']}: {g['target']} (${g['amount']:,.0f})"
            for g in self.goals
        ]) or "None"

        return f"""User Profile:
- Name: {p.get("name", "User")}
- Age: {p.get("age", "N/A")}
- Monthly Income: ${total_income:,.2f}
- Monthly Expenses: ${total_expenses:,.2f}
- Net Cash Flow: ${total_income - total_expenses:,.2f}
- Habits: {p.get("habits", "N/A")}
Financial Goals:
{goals}"""

    def chat(self, user_inp: str) -> str:
        if len(self.history) == 0:
            message = f"{self._build_context()}\n\nUser: {user_inp}"
        else:
            message = user_inp

        content = types.Content(
            role="user",
            parts=[types.Part(text=message)]
        )

        reply = ""

        async def run_agent():
            nonlocal reply
            async for event in self.runner.run_async(
                user_id="plutos_user",
                session_id=self.session.id,
                new_message=content
            ):
                if event.is_final_response():
                    if event.content and event.content.parts:
                     
                     reply = event.content.parts[0].text
                    break

        asyncio.run(run_agent())


        if not reply:
            reply = "I'm sorry I didn't get that response, try again."

        self.history.append({"role": "user", "content": user_inp})
        self.history.append({"role": "assistant", "content": reply})
        return reply
    

    def clear_history(self):
        self.history = []
        self.session = asyncio.run(
            session_service.create_session(
                app_name="plutos",
                user_id="plutos_user"
            )
        )

        

    def update_profile(self, user_profile: dict, goals: list):
        self.user_profile = user_profile
        self.goals        = goals
        self.clear_history()

    def get_history(self) -> list[dict]:
        return self.history