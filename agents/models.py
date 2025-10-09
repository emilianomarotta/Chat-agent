from langchain_google_genai import ChatGoogleGenerativeAI
from core.config import settings
from agents.tools import TOOLS

llm = ChatGoogleGenerativeAI(model=settings.gemini_model, google_api_key=settings.google_api_key, temperature=0)
llm_with_tools = llm.bind_tools(TOOLS)
