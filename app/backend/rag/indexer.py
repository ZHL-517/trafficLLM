"""兼容入口：构建与加载向量库。"""
from app.backend.core.config import get_settings
from app.backend.rag.traffic_rag import build_faiss_index, load_faiss_index


def build_or_load_vector_store():
    settings = get_settings()
    try:
        return load_faiss_index(settings.vector_store_path)
    except Exception:
        return build_faiss_index(settings.rag_data_dir, settings.vector_store_path)
