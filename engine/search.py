"""
检索业务编排 — 串联 CLIP 特征提取与 FAISS 向量检索。
"""
from PIL import Image
from engine.clip_embedder import ClipEmbedder
from engine.milvus_store import VectorStore


class ImageSearchEngine:
    """图片相似度检索引擎。"""

    def __init__(self):
        self.embedder = ClipEmbedder()
        self.store = VectorStore()

    def search_by_image(self, image: Image.Image, top_k: int = 10,
                         min_score: float = 0.0) -> list[dict]:
        """上传图片 → 相似度检索 → 已过滤+已排序的结果列表。"""
        vector = self.embedder.embed_image(image)
        return self.store.search(vector, top_k=top_k, min_score=min_score)

    def search_by_path(self, image_path: str, top_k: int = 10,
                       min_score: float = 0.0) -> list[dict]:
        """通过图片路径检索。"""
        image = Image.open(image_path).convert("RGB")
        return self.search_by_image(image, top_k, min_score)

    def import_images(self, image_paths: list[str], progress_callback=None) -> int:
        """
        批量导入图片：读取 → 编码 → 入库。
        progress_callback(i, total) 用于 UI 进度更新。
        返回成功导入数量。
        """
        images = []
        metadatas = []
        valid_paths = []

        for path in image_paths:
            try:
                img = Image.open(path).convert("RGB")
                w, h = img.size
                import os
                images.append(img)
                metadatas.append({
                    "image_path": path,
                    "filename": os.path.basename(path),
                    "width": w,
                    "height": h,
                    "file_size": os.path.getsize(path),
                })
                valid_paths.append(path)
            except Exception:
                continue

        if not images:
            return 0

        total = len(images)
        batch_size = 8
        imported = 0

        for start in range(0, total, batch_size):
            end = min(start + batch_size, total)
            batch_images = images[start:end]
            batch_meta = metadatas[start:end]
            vectors = self.embedder.embed_images(batch_images)
            imported += self.store.insert(vectors, batch_meta)
            if progress_callback:
                progress_callback(end, total)

        return imported

    def reset_database(self):
        """清空所有数据并重建。"""
        self.store.drop()

    @property
    def image_count(self) -> int:
        return self.store.count
