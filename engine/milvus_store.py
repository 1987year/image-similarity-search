"""
FAISS + SQLite 向量存储 — 余弦相似度检索引擎。
FAISS IndexFlatIP 计算归一化向量的内积（= 余弦相似度），SQLite 存储元数据。
"""
import os
import sqlite3
import numpy as np
import faiss
from config import VECTOR_STORE_PATH, VECTOR_DIM


class VectorStore:
    """FAISS + SQLite 向量存储，每次操作创建新连接，保证线程安全。"""

    def __init__(self):
        os.makedirs(VECTOR_STORE_PATH, exist_ok=True)
        self._index_path = os.path.join(VECTOR_STORE_PATH, "index.faiss")
        self._db_path = os.path.join(VECTOR_STORE_PATH, "metadata.db")
        self._ensure_store()

    def _get_conn(self) -> sqlite3.Connection:
        return sqlite3.connect(
            self._db_path,
            check_same_thread=False,
            timeout=10,
        )

    # ========== 索引管理 ==========

    def _ensure_store(self):
        self._index = self._load_or_create_index()
        try:
            conn = self._get_conn()
            conn.execute("""
                CREATE TABLE IF NOT EXISTS images (
                    id INTEGER PRIMARY KEY,
                    image_path TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    width INTEGER DEFAULT 0,
                    height INTEGER DEFAULT 0,
                    file_size INTEGER DEFAULT 0
                )
            """)
            conn.commit()
        except Exception:
            pass
        finally:
            conn.close()

    def _load_or_create_index(self):
        if os.path.exists(self._index_path):
            return faiss.read_index(self._index_path)
        # IndexFlatIP: 内积索引，向量已 L2 归一化 → 内积 = 余弦相似度
        # IndexIDMap 包装以支持自定义 ID
        return faiss.IndexIDMap(faiss.IndexFlatIP(VECTOR_DIM))

    def _save_index(self):
        try:
            faiss.write_index(self._index, self._index_path)
        except Exception:
            pass

    def drop(self):
        try:
            self._index.reset()
            self._save_index()
            conn = self._get_conn()
            conn.execute("DELETE FROM images")
            conn.commit()
        except Exception:
            pass
        finally:
            conn.close()

    # ========== 数据操作 ==========

    def insert(self, vectors: np.ndarray, metadatas: list[dict]) -> int:
        if len(vectors) == 0:
            return 0
        conn = self._get_conn()
        try:
            # 确保向量已归一化（防御性检查）
            norms = np.linalg.norm(vectors, axis=1, keepdims=True)
            vectors = vectors / np.maximum(norms, 1e-8)

            ids = np.arange(self._index.ntotal, self._index.ntotal + len(vectors))
            self._index.add_with_ids(vectors.astype(np.float32), ids.astype(np.int64))
            self._save_index()

            rows = [
                (int(i), m["image_path"], m["filename"],
                 m.get("width", 0), m.get("height", 0), m.get("file_size", 0))
                for i, m in zip(ids, metadatas)
            ]
            conn.executemany(
                "INSERT INTO images (id, image_path, filename, width, height, file_size) "
                "VALUES (?, ?, ?, ?, ?, ?)", rows
            )
            conn.commit()
            return len(vectors)
        except Exception:
            return 0
        finally:
            conn.close()

    def search(self, query_vector: np.ndarray, top_k: int = 10,
               min_score: float = 0.0) -> list[dict]:
        """
        余弦相似度检索（使用内积，向量已归一化）。
        score 范围 0~1，1 表示完全相同。
        结果按 score 降序排列。
        """
        if self._index.ntotal == 0:
            return []
        conn = self._get_conn()
        try:
            # 确保查询向量归一化
            q_norm = np.linalg.norm(query_vector)
            if q_norm > 0:
                query_vector = query_vector / q_norm

            vec = query_vector.reshape(1, -1).astype(np.float32)
            distances, indices = self._index.search(vec, top_k)

            result = []
            seen = set()
            for dist, idx in zip(distances[0], indices[0]):
                int_idx = int(idx)
                if int_idx < 0 or int_idx in seen:
                    continue
                score = float(dist)
                if score < min_score:
                    continue
                seen.add(int_idx)
                row = conn.execute(
                    "SELECT image_path, filename, width, height, file_size "
                    "FROM images WHERE id = ?", (int_idx,)
                ).fetchone()
                if row is None:
                    continue
                result.append({
                    "id": int_idx,
                    "score": round(score, 4),
                    "image_path": row[0],
                    "filename": row[1],
                    "width": row[2],
                    "height": row[3],
                    "file_size": row[4],
                })
            # FAISS IndexFlatIP 已按内积降序排列，无需再次排序
            return result
        except Exception:
            return []
        finally:
            conn.close()

    @property
    def count(self) -> int:
        try:
            return self._index.ntotal
        except Exception:
            return 0

    @property
    def is_ready(self) -> bool:
        return True
