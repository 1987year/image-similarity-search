"""
CLIP 模型封装 — 单例加载，严格匹配 CLIP 训练预处理流程。
预处理步骤（与 CLIP 训练完全一致）：
  1. 缩放到 224×224
  2. RGB 模式
  3. 标准化: mean=[0.48145466, 0.4578275, 0.40821073]
              std=[0.26862954, 0.26130258, 0.27577711]
  4. L2 归一化输出向量
"""
import os
import numpy as np
from config import CLIP_MODEL_NAME, CLIP_PRETRAINED, MODEL_DIR, VECTOR_DIM

# CLIP ViT-B/32 训练时使用的标准化参数
CLIP_MEAN = (0.48145466, 0.4578275, 0.40821073)
CLIP_STD = (0.26862954, 0.26130258, 0.27577711)


class ClipEmbedder:
    """CLIP ViT-B/32 特征提取器（单例模式）。"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._load_model()
        self._initialized = True

    def _load_model(self):
        import open_clip

        os.environ.setdefault("HF_HOME", MODEL_DIR)
        os.environ.setdefault("TORCH_HOME", MODEL_DIR)

        self.model, _, self.preprocess = open_clip.create_model_and_transforms(
            CLIP_MODEL_NAME, pretrained=CLIP_PRETRAINED
        )
        self.model.eval()

        import torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = self.model.to(self.device)

    @property
    def dim(self) -> int:
        return VECTOR_DIM

    def _preprocess_pil(self, image):
        """对 PIL Image 执行 CLIP 标准预处理：缩放到 224 + 转 RGB + 标准化。"""
        # open_clip 的 preprocess 已内置 Resize(224) → CenterCrop(224) → ToTensor → Normalize
        # 这里确保输入始终是 RGB 模式
        if image.mode != "RGB":
            image = image.convert("RGB")
        return self.preprocess(image)

    def embed_image(self, image) -> np.ndarray:
        """
        单张 PIL Image → L2 归一化向量 (512,)。
        向量已归一化，可直接用于内积/余弦相似度计算。
        """
        import torch

        img_tensor = self._preprocess_pil(image).unsqueeze(0).to(self.device)
        with torch.no_grad():
            features = self.model.encode_image(img_tensor)
            features = self._l2_normalize(features)
        return features.cpu().numpy().astype(np.float32).flatten()

    def embed_images(self, images: list) -> np.ndarray:
        """
        批量 PIL Image → L2 归一化向量 (N, 512)。
        """
        import torch

        batch = torch.stack([self._preprocess_pil(img) for img in images]).to(self.device)
        with torch.no_grad():
            features = self.model.encode_image(batch)
            features = self._l2_normalize(features)
        return features.cpu().numpy().astype(np.float32)

    def _l2_normalize(self, features):
        """L2 归一化，|v| = 1，确保内积等价于余弦相似度。"""
        return features / features.norm(dim=-1, keepdim=True)
