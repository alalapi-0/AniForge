# -*- coding: utf-8 -*-
"""
环境检测：检查 Python 版本、关键包、FFmpeg 可用性、GPU/CUDA 等。
首轮仅生成报告，不强制安装。
"""
import json
import platform
import shutil
import subprocess
from typing import Dict, Any
from rich import print

REQUIRED_PY_PKGS = [
    ("toml", "toml"),
    # ("opencv-python", "cv2"),   # 后续轮次再启用重包
]


def _check_python() -> Dict[str, Any]:
    """收集 Python 与平台信息。"""
    return {
        "python_version": platform.python_version(),
        "implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
    }


def _check_packages() -> Dict[str, Any]:
    """逐项尝试导入关键包，记录可用性。"""
    results = {}
    for pip_name, import_name in REQUIRED_PY_PKGS:
        try:
            __import__(import_name)
            results[pip_name] = True
        except Exception:
            results[pip_name] = False
    return results


def _check_ffmpeg() -> Dict[str, Any]:
    """检查 ffmpeg/ffprobe 是否在 PATH 中可执行。"""
    ffmpeg = shutil.which("ffmpeg") is not None
    ffprobe = shutil.which("ffprobe") is not None
    return {"ffmpeg": ffmpeg, "ffprobe": ffprobe}


def _check_cuda() -> Dict[str, Any]:
    """尽量温和地探测 CUDA/GPU（不依赖 torch）。"""
    nvidia_smi = shutil.which("nvidia-smi") is not None
    gpus = []
    if nvidia_smi:
        try:
            # 调用 nvidia-smi 列表化 GPU（若失败则忽略）
            out = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                text=True,
            )
            gpus = [line.strip() for line in out.splitlines() if line.strip()]
        except Exception:
            pass
    return {"nvidia_smi": nvidia_smi, "gpus": gpus}


def run_env_check(save_json: bool = True) -> Dict[str, Any]:
    """执行环境检测并可选写入 env_report.json。"""
    report = {
        "python": _check_python(),
        "packages": _check_packages(),
        "ffmpeg": _check_ffmpeg(),
        "cuda": _check_cuda(),
    }
    print("[bold cyan]=== AniForge Environment Report ===[/bold cyan]")
    print(report)

    if save_json:
        with open("env_report.json", "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print("[green]Saved env_report.json[/green]")

    return report
