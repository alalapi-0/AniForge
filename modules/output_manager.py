# -*- coding: utf-8 -*-
"""
输出路径与命名：首轮仅规划，不实际写出媒体文件。
"""
import os
import datetime as dt


def plan_output_path(user_path: str, style: str) -> str:
    """
    规划输出路径：在 runs/{date}/{style}/ 下组织，保留用户文件名。
    """
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    base_dir = os.path.join("runs", stamp, style)
    os.makedirs(base_dir, exist_ok=True)
    # 返回用户指定文件名映射到 runs 目录下
    filename = os.path.basename(user_path)
    return os.path.join(base_dir, filename)
