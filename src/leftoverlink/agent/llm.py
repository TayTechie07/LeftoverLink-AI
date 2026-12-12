
from langchain_groq import ChatGroq
from leftoverlink.config import settings


def get_llm():
    """Initialize and return the Groq language model."""

    if not settings.GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing. Check your .env file."
        )

    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        groq_api_key=settings.GROQ_API_KEY,
    )

    return llm
