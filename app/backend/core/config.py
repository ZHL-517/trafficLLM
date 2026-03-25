"""项目配置。"""
from functools import lru_cache
import os
from pydantic import BaseModel, Field
from dotenv import load_dotenv


load_dotenv()


class Settings(BaseModel):
    """统一配置对象。"""

    app_name: str = "智能交通决策助手"
    openai_api_key: str = Field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    openai_base_url: str = Field(default_factory=lambda: os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    model_name: str = Field(default_factory=lambda: os.getenv("MODEL_NAME", "gpt-4o-mini"))
    embedding_model: str = Field(default_factory=lambda: os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"))
    rag_data_dir: str = Field(default_factory=lambda: os.getenv("RAG_DATA_DIR", "data"))
    vector_store_path: str = Field(default_factory=lambda: os.getenv("VECTOR_STORE_PATH", "data/vector_store/faiss_index"))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
