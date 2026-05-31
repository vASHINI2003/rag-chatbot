from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()


class GroqService:
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    def chat(self, messages: list[dict], max_tokens: int = 1024) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            
            max_tokens=max_tokens,
            temperature=0.7,
        )
        return response.choices[0].message.content


groq_service = GroqService()
