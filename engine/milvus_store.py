"""
向量存储 — ChromaDB 持久化封装。
余弦相似度检索，数据自动持久化到磁盘，重启不丢失。
"""
import os
import numpy as np
import chromadb
from chromadb.config import Settings
from chromadb.errors import NotFoundError
from config import MILVUS_DIR, COLLECTION_NAME, VECTOR_DIM


class MilvusStore:
    """向量存储封装，接口保持与 Milvus 一致。"""

    def __init__(self):
        os.makedirs(MILVUS_DIR, exist_ok=True)
        self._client = chromadb.PersistentClient(
            path=MILVUS_DIR,
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self._ensure_collection()

    def _ensure_collection(self):
        """获取或创建集合（余弦距离 + 512 维）。"""
        try:
            return self._client.get_collection(COLLECTION_NAME)
        except NotFoundError:
            return self._client.create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )

    # ---- 属性 ----

    @property
    def count(self) -> int:
        return self.collection.count()

    @property
    def is_ready(self) -> bool:
        return True

    # ---- 数据操作 ----

    def insert(self, vectors: np.ndarray, metadatas: list[dict]) -> int:
        """写入向量与元数据，自动分配 ID。"""
        ids = [str(i) for i in range(self.count, self.count + len(vectors))]
        self.collection.add(
            embeddings=vectors.tolist(),
            ids=ids,
            metadatas=metadatas,
        )
        return len(vectors)

    def search(self, query_vector: np.ndarray, top_k: int = 10,
               min_score: float = 0.0) -> list[dict]:
        """
        余弦相似度检索。
        ChromaDB 返回的 distance 范围 [0, 2]，转为相似度 score = 1 - distance/2。
        """
        if self.count == 0:
            return []

        results = self.collection.query(
            query_embeddings=[query_vector.tolist()],
            n_results=top_k,
            include=["metadatas", "distances"],
        )

        hits = []
        for dist, meta in zip(
            results["distances"][0],
            results["metadatas"][0],
        ):
            # cosine distance → similarity score
            score = 1.0 - dist / 2.0
            if score < min_score:
                continue
            hits.append({
                "score": round(score, 4),
                "image_path": meta.get("image_path", ""),
                "filename": meta.get("filename", ""),
                "width": meta.get("width", 0),
                "height": meta.get("height", 0),
                "file_size": meta.get("file_size", 0),
            })
        return hits

    def drop(self):
        """清空向量库。"""
        self._client.delete_collection(COLLECTION_NAME)
        self.collection = self._ensure_collection()

    def close(self):
        pass
