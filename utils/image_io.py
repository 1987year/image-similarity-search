"""
图片 I/O 工具：读写、缩略图、base64 编码。
"""
import os
import io
import base64
from PIL import Image


THUMB_SIZE = (256, 256)
MAX_UPLOAD_MB = 50


def save_uploaded_image(uploaded_file, dest_dir: str) -> str:
    """保存上传文件到目标目录，返回保存路径。"""
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = os.path.join(dest_dir, os.path.basename(uploaded_file.name or "upload.jpg"))
    with open(dest_path, "wb") as f:
        f.write(uploaded_file.read() if hasattr(uploaded_file, "read") else uploaded_file.getbuffer())
    return dest_path


def load_and_convert(path: str) -> Image.Image:
    """加载图片并转为 RGB。"""
    return Image.open(path).convert("RGB")


def make_thumbnail(image: Image.Image, size: tuple = THUMB_SIZE) -> Image.Image:
    """生成缩略图（保持宽高比）。"""
    img = image.copy()
    img.thumbnail(size)
    return img


def image_to_base64(image: Image.Image, fmt: str = "JPEG") -> str:
    """PIL Image → base64 字符串（用于 HTML 嵌入）。"""
    buf = io.BytesIO()
    image.save(buf, format=fmt)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def image_path_to_base64(path: str, size: tuple = THUMB_SIZE) -> str:
    """读取图片路径 → 缩略图 → base64。"""
    img = load_and_convert(path)
    thumb = make_thumbnail(img, size)
    return image_to_base64(thumb)


def validate_image(uploaded_file) -> tuple[bool, str]:
    """校验上传文件是否为合法图片。"""
    if uploaded_file is None:
        return False, "未选择文件"
    try:
        size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
        if size_mb > MAX_UPLOAD_MB:
            return False, f"文件过大（{size_mb:.1f}MB，上限 {MAX_UPLOAD_MB}MB）"
        Image.open(uploaded_file).verify()
        return True, ""
    except Exception:
        return False, "无法识别的图片格式"
