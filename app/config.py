
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch


# Load environment variables
load_dotenv()

# Retrieve API keys
groq_api_key = os.getenv("GROQ_API_KEY")
tavily_api_key = os.getenv("TAVILY_API_KEY")

# Validate API keys
if not groq_api_key:
    raise ValueError("GROQ_API_KEY not found")

if not tavily_api_key:
    raise ValueError("TAVILY_API_KEY not found")


# Initialize Groq LLM
llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    temperature=0,
    api_key=groq_api_key
)


# Initialize Tavily Search
tavily = TavilySearch(
    max_results=5,
    topic="general",
    api_key=tavily_api_key
)
