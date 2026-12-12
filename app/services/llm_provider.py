
from langchain_groq import ChatGroq

from app.core.config import GROQ_API_KEY, GROQ_MODEL


class LLMProvider:

    def __init__(self):
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model=GROQ_MODEL,
            temperature=0,
            max_tokens=4096,
            reasoning_effort="low",
            reasoning_format="hidden"
        )

    def get_llm(self):
        return self.llm
