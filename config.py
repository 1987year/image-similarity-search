"""
全局配置 — 单文件集中管理，方便打包时路径适配。
"""
import os
import sys

# ---- 运行时根目录（兼容 PyInstaller 打包后的路径） ----
if getattr(sys, "frozen", False):
    ROOT = os.path.dirname(sys.executable)
else:
    ROOT = os.path.dirname(os.path.abspath(__file__))

# ---- 数据 & 模型目录 ----
DATA_DIR = os.path.join(ROOT, "data")
IMAGE_DIR = os.path.join(DATA_DIR, "images")
VECTOR_STORE_PATH = os.path.join(DATA_DIR, "vector_store")
MODEL_DIR = os.path.join(ROOT, "models")

# ---- 向量参数 ----
VECTOR_DIM = 512
METRIC_TYPE = "COSINE"

# ---- CLIP 模型参数 ----
CLIP_MODEL_NAME = "ViT-B-32"
CLIP_PRETRAINED = "openai"

# ---- 支持的图片格式 ----
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".gif", ".tiff"}

# ---- 检索默认值 ----
DEFAULT_TOP_K = 10
MAX_TOP_K = 50

# ---- 启动时确保必要目录存在 ----
os.makedirs(IMAGE_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)
