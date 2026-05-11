"""
批量文件扫描器 — 递归遍历目录收集支持的图片文件。
"""
import os
from config import SUPPORTED_EXTENSIONS


def scan_images(folder_path: str) -> list[str]:
    """递归扫描目录，返回所有支持格式图片的绝对路径列表。"""
    result = []
    if not os.path.isdir(folder_path):
        return result
    for root, _, files in os.walk(folder_path):
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext in SUPPORTED_EXTENSIONS:
                result.append(os.path.join(root, f))
    return result


def scan_images_with_stats(folder_path: str) -> dict:
    """
    扫描并返回统计信息。
    {
        "total": 总数,
        "skipped": 跳过数（非图片），
        "by_ext": {".jpg": 5, ...},
        "files": [绝对路径列表]
    }
    """
    files = scan_images(folder_path)
    by_ext = {}
    for fp in files:
        ext = os.path.splitext(fp)[1].lower()
        by_ext[ext] = by_ext.get(ext, 0) + 1
    return {"total": len(files), "by_ext": by_ext, "files": files}
