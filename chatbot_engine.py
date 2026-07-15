"""
chatbot_engine.py
Core chatbot logic: connects to Google Gemini via LangChain,
maintains conversation memory manually, and returns responses.
"""

import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise ValueError(
        "GOOGLE_API_KEY not found. Make sure you have a .env file "
        "with GOOGLE_API_KEY=your_key_here in the project folder."
    )


class ChatSession:
    def __init__(self, temperature: float = 0.7):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-flash-lite-latest",
            google_api_key=API_KEY,
            temperature=temperature,
        )
        self.history = [
            SystemMessage(content="You are a helpful, friendly AI assistant.")
        ]

    def send_message(self, user_message: str) -> str:
        self.history.append(HumanMessage(content=user_message))
        try:
            response = self.llm.invoke(self.history)
            raw_content = response.content

            if isinstance(raw_content, str):
                reply = raw_content
            elif isinstance(raw_content, list):
                text_parts = []
                for block in raw_content:
                    if isinstance(block, dict) and block.get("type") == "text":
                        text_parts.append(block.get("text", ""))
                    elif isinstance(block, str):
                        text_parts.append(block)
                reply = "".join(text_parts).strip()
            else:
                reply = str(raw_content)

            self.history.append(AIMessage(content=reply))
            return reply
        except Exception as e:
            return f"Sorry, I ran into an error: {str(e)}"


def create_chatbot(temperature: float = 0.7) -> ChatSession:
    return ChatSession(temperature=temperature)


def get_response(session: ChatSession, user_message: str) -> str:
    return session.send_message(user_message)


if __name__ == "__main__":
    print("Testing Gemini connection...\n")
    bot = create_chatbot()
    test_message = "Hello! Can you introduce yourself in one sentence?"
    print(f"You: {test_message}")
    reply = get_response(bot, test_message)
    print(f"Bot: {reply}")
    print("\nConnection test complete.")