import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

GEMINI_MODEL = "gemini-2.0-flash"
EMBEDDING_MODEL = "text-embedding-004"

CHUNK_SIZE = 400
CHUNK_OVERLAP = 40
TOP_K = 3

RETRIEVAL_CONFIDENCE_THRESHOLD = 0.25

PERSONAS = [
    "Technical Expert",
    "Frustrated User",
    "Business Executive"
]
