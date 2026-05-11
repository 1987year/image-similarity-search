import os

# ===== 项目路径 =====
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT_DIR, "data")
MILVUS_DIR = os.path.join(ROOT_DIR, "milvus_data")
MODEL_DIR = os.path.join(ROOT_DIR, "models")

# ===== 向量存储配置（Milvus Lite 持久化） =====
COLLECTION_NAME = "image_vectors"
VECTOR_DIM = 512

# ===== CLIP 模型配置 =====
CLIP_MODEL_NAME = "ViT-B-32"
CLIP_PRETRAINED = "openai"

# ===== 应用配置 =====
DEFAULT_TOP_K = 20
MAX_TOP_K = 100
BATCH_SIZE = 8
SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")

# ===== 确保目录存在 =====
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MILVUS_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)
