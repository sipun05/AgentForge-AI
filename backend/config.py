import os
from dotenv import load_dotenv

# Load environmental configs
load_dotenv()

class Settings:
    # LLM configurations
    # Priority: ollama (local free) > groq (cloud free) > claude/gpt4/gemini
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    DEFAULT_LLM: str = os.getenv("DEFAULT_LLM", "ollama")  # ollama | groq | claude | gpt4 | gemini

    # MCP keys
    BRAVE_SEARCH_API_KEY: str = os.getenv("BRAVE_SEARCH_API_KEY", "")
    FIRECRAWL_API_KEY: str = os.getenv("FIRECRAWL_API_KEY", "")
    APOLLO_API_KEY: str = os.getenv("APOLLO_API_KEY", "")

    # DB & Redis connection urls
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./agentai_forge.db")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")

    # Security JWT tokens
    JWT_SECRET: str = os.getenv("JWT_SECRET", "agentaiforgesecretkey123")
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))  # 24 hours

    # Slack notification hook
    SLACK_WEBHOOK_URL: str = os.getenv("SLACK_WEBHOOK_URL", "")

settings = Settings()
