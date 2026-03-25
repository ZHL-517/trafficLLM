"""文档入库脚本：从 /data 加载 txt/pdf 并构建 FAISS 索引。"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.backend.core.config import get_settings
from app.backend.rag.traffic_rag import build_faiss_index


if __name__ == "__main__":
    settings = get_settings()
    db = build_faiss_index(settings.rag_data_dir, settings.vector_store_path)
    print(f"索引构建完成，共 {db.index.ntotal} 条向量，目录: {settings.vector_store_path}")
