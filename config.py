import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI API Key (필수)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError(
        "⚠️ OPENAI_API_KEY가 설정되지 않았습니다.\n"
        ".env 파일을 생성하고 API 키를 입력하세요.\n"
        "예시: .env.example 파일을 참고하세요."
    )
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

PERSIST_DIRECTORY = os.getenv(
    "CHROMA_PERSIST_DIRECTORY",
    "./chroma_db"
)
COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "NH_KB_SH_bank")

EMB_MODEL_NAME = os.getenv("EMBEDDING_MODEL", "nlpai-lab/KURE-v1")
EMB_MODEL_KWARGS = {"device": "cpu"}
EMB_ENCODE_KWARGS = {"normalize_embeddings": True}

SEARCH_K = int(os.getenv("SEARCH_K", "5"))
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
