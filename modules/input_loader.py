# -*- coding: utf-8 -*-
"""
输入探测：判断图片/视频并提取基本元信息（尽量不依赖重库）。
"""
import os
from typing import Dict, Any

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}
VIDEO_EXT = {".mp4", ".mov", ".avi", ".mkv"}


def _file_ext(path: str) -> str:
    """返回小写拓展名。"""
    return os.path.splitext(path)[1].lower()


def probe_input(path: str) -> Dict[str, Any]:
    """
    探测输入媒体类型与基本信息。
    首轮不读取像素/帧，仅返回类型与占位信息。
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Input not found: {path}")

    ext = _file_ext(path)
    if ext in IMAGE_EXT:
        media_type = "image"
        meta = {"width": None, "height": None, "mode": None}  # 后续用 PIL 或 cv2 获取
    elif ext in VIDEO_EXT:
        media_type = "video"
        meta = {
            "fps": None,
            "duration": None,
            "resolution": None,
            "frames": None,
        }  # 后续用 ffprobe 获取
    else:
        raise ValueError(f"Unsupported input type: {ext}")

    return {
        "path": path,
        "type": media_type,
        "meta": meta,
        "ext": ext,
        "size_bytes": os.path.getsize(path),
    }
