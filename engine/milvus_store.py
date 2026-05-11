"""
向量存储 — Milvus Lite 封装。
自动管理嵌入式 Milvus 服务生命周期与集合。
"""
import os
import numpy as np
from milvus import default_server
from pymilvus import (
    connections, Collection, FieldSchema,
    CollectionSchema, DataType, utility,
)
from config import MILVUS_DIR, COLLECTION_NAME, VECTOR_DIM


class VectorStore:
    def __init__(self):
        os.makedirs(MILVUS_DIR, exist_ok=True)
        self._start_server()
        self._connect()
        self.collection = self._ensure_collection()

    # ---- 生命周期 ----

    def _start_server(self):
        default_server.cleanup = False
        default_server.data_path = MILVUS_DIR
        try:
            default_server.start()
        except RuntimeError:
            pass

    def _connect(self):
        connections.connect(
            alias="default",
            host="127.0.0.1",
            port=default_server.listen_port,
        )

    def close(self):
        connections.disconnect("default")

    # ---- 集合管理 ----

    def _ensure_collection(self) -> Collection:
        if utility.has_collection(COLLECTION_NAME):
            collection = Collection(COLLECTION_NAME)
        else:
            fields = [
                FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
                FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=VECTOR_DIM),
                FieldSchema(name="image_path", dtype=DataType.VARCHAR, max_length=1000),
                FieldSchema(name="filename", dtype=DataType.VARCHAR, max_length=255),
                FieldSchema(name="width", dtype=DataType.INT64),
                FieldSchema(name="height", dtype=DataType.INT64),
                FieldSchema(name="file_size", dtype=DataType.INT64),
            ]
            schema = CollectionSchema(fields, description="图片向量检索库")
            collection = Collection(COLLECTION_NAME, schema)
            collection.create_index(
                field_name="vector",
                index_params={
                    "metric_type": "IP",
                    "index_type": "IVF_FLAT",
                    "params": {"nlist": 128},
                },
            )
        collection.load()
        return collection

    def drop(self):
        name = self.collection.name
        self.collection.release()
        utility.drop_collection(name)
        self.collection = self._ensure_collection()

    # ---- 属性 ----

    @property
    def count(self) -> int:
        self.collection.flush()
        return self.collection.num_entities

    @property
    def is_ready(self) -> bool:
        return True

    # ---- 数据操作 ----

    def insert(self, vectors: np.ndarray, metadatas: list[dict]) -> int:
        self.collection.insert([
            vectors,
            [m["image_path"] for m in metadatas],
            [m["filename"] for m in metadatas],
            [m.get("width", 0) for m in metadatas],
            [m.get("height", 0) for m in metadatas],
            [m.get("file_size", 0) for m in metadatas],
        ])
        self.collection.flush()
        return len(vectors)

    def search(self, query_vector: np.ndarray, top_k: int = 10,
               min_score: float = 0.0) -> list[dict]:
        if self.collection.num_entities == 0:
            return []

        self.collection.load()
        results = self.collection.search(
            data=[query_vector],
            anns_field="vector",
            param={"metric_type": "IP", "params": {"nprobe": 10}},
            limit=top_k,
            output_fields=["image_path", "filename", "width", "height", "file_size"],
        )

        hits = []
        for hit in results[0]:
            if hit.score < min_score:
                continue
            hits.append({
                "id": hit.id,
                "score": round(hit.score, 4),
                "image_path": hit.entity.get("image_path"),
                "filename": hit.entity.get("filename"),
                "width": hit.entity.get("width"),
                "height": hit.entity.get("height"),
                "file_size": hit.entity.get("file_size"),
            })
        return hits
