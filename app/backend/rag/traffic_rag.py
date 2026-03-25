"""交通知识 RAG 模块：文档入库 + Top-K 检索 + 简易 rerank。"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Sequence
import hashlib
import math

from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_openai import OpenAIEmbeddings

from app.backend.core.config import get_settings


class LocalHashEmbeddings(Embeddings):
    """无外部依赖的本地 embedding（演示用，便于开箱即跑）。"""

    def __init__(self, dim: int = 256) -> None:
        self.dim = dim

    def _embed_text(self, text: str) -> List[float]:
        vec = [0.0] * self.dim
        tokens = text.lower().split()
        if not tokens:
            return vec
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "little") % self.dim
            vec[idx] += 1.0
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed_text(t) for t in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed_text(text)


@dataclass
class RAGResult:
    content: str
    source: str
    score: float


def get_embeddings() -> Embeddings:
    """优先 OpenAI 兼容 embedding，若未配置 key 则回退到本地 embedding。"""
    settings = get_settings()
    if settings.openai_api_key:
        return OpenAIEmbeddings(
            model=settings.embedding_model,
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
    return LocalHashEmbeddings()


def load_documents(data_dir: str | Path) -> List[Document]:
    """从 /data 加载 txt 或 pdf。"""
    data_path = Path(data_dir)
    docs: List[Document] = []

    txt_files = sorted(data_path.rglob("*.txt"))
    pdf_files = sorted(data_path.rglob("*.pdf"))

    for file in txt_files:
        docs.extend(TextLoader(str(file), encoding="utf-8").load())
    for file in pdf_files:
        docs.extend(PyPDFLoader(str(file)).load())

    if not docs:
        raise ValueError(f"在目录 {data_path} 下未发现 txt/pdf 文档")
    return docs


def split_documents(documents: Sequence[Document], chunk_size: int = 400, chunk_overlap: int = 80) -> List[Document]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return splitter.split_documents(list(documents))


def build_faiss_index(data_dir: str | Path, index_dir: str | Path) -> FAISS:
    """文档入库：加载 -> 切分 -> embedding -> FAISS 保存。"""
    docs = load_documents(data_dir)
    chunks = split_documents(docs)
    vectordb = FAISS.from_documents(chunks, get_embeddings())

    out = Path(index_dir)
    out.mkdir(parents=True, exist_ok=True)
    vectordb.save_local(str(out))
    return vectordb


def load_faiss_index(index_dir: str | Path) -> FAISS:
    return FAISS.load_local(
        str(index_dir),
        get_embeddings(),
        allow_dangerous_deserialization=True,
    )


def rerank(query: str, docs: Sequence[Document]) -> List[Document]:
    """预留 rerank 接口：先用关键词重叠做简单实现。"""
    q_tokens = set(query.lower().split())

    def score(doc: Document) -> int:
        d_tokens = set(doc.page_content.lower().split())
        return len(q_tokens.intersection(d_tokens))

    return sorted(docs, key=score, reverse=True)


def retrieve_top_k(query: str, k: int = 3, index_dir: str | Path | None = None, use_rerank: bool = True) -> List[RAGResult]:
    settings = get_settings()
    index_path = Path(index_dir or settings.vector_store_path)
    vectordb = load_faiss_index(index_path)

    docs_and_scores = vectordb.similarity_search_with_score(query, k=max(k * 2, k))
    docs = [d for d, _ in docs_and_scores]
    if use_rerank:
        docs = rerank(query, docs)

    selected = docs[:k]
    results: List[RAGResult] = []
    for i, doc in enumerate(selected):
        source = str(doc.metadata.get("source", "unknown"))
        results.append(RAGResult(content=doc.page_content, source=source, score=float(k - i)))
    return results
