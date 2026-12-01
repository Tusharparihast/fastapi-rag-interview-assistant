import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is not configured.")

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSION = 3072

QDRANT_URL = "http://localhost:6333"
QDRANT_COLLECTION = "document_chunks"

DATABASE_URL = os.getenv("DATABASE_URL")

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

GENERATION_MODEL = os.getenv(
    "GENERATION_MODEL",
    "gemini-3.5-flash-lite",
)