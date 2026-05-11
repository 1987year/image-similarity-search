"""CLIP 图片特征提取器 — 单例，输出 L2 归一化的 512 维向量。"""
import os
import numpy as np
import open_clip
import torch
from PIL import Image
from config import CLIP_MODEL_NAME, CLIP_PRETRAINED, MODEL_DIR


class ClipEmbedder:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        os.environ.setdefault("HF_HOME", MODEL_DIR)
        self.model, _, self.preprocess = open_clip.create_model_and_transforms(
            CLIP_MODEL_NAME, pretrained=CLIP_PRETRAINED
        )
        self.model.eval()
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = self.model.to(self.device)
        self._initialized = True

    def _encode(self, images: torch.Tensor) -> np.ndarray:
        """编码并 L2 归一化 → 余弦相似度等价于内积。"""
        with torch.no_grad():
            features = self.model.encode_image(images)
            features = features / features.norm(dim=-1, keepdim=True)
        return features.cpu().numpy().astype(np.float32)

    def embed_image(self, image: Image.Image) -> np.ndarray:
        """单张图片 → (512,) L2 归一化向量。"""
        img = self.preprocess(image).unsqueeze(0).to(self.device)
        return self._encode(img).flatten()

    def embed_images(self, images: list[Image.Image]) -> np.ndarray:
        """批量图片 → (N, 512) L2 归一化向量。"""
        batch = torch.stack([self.preprocess(img) for img in images]).to(self.device)
        return self._encode(batch)
