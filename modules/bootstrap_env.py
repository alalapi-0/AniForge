# -*- coding: utf-8 -*-
"""
一键补齐环境：根据 env_check 的缺项执行 pip 安装。
首轮仅覆盖 Python 依赖；不下载模型权重；不触碰 CUDA 驱动。
"""
import subprocess
from typing import List
from .env_check import run_env_check
from rich import print

PIP_TARGETS = [
    "toml>=0.10.2",
    "rich>=13.7.1",
    # 后续轮次可追加：opencv-python, ffmpeg-python, torch, diffusers 等
]


def _pip_install(pkgs: List[str]) -> None:
    """调用 pip 安装列表中的依赖。"""
    cmd = ["python", "-m", "pip", "install", "-U"] + pkgs
    subprocess.check_call(cmd)


def bootstrap(assume_yes: bool = False, cpu_only: bool = True) -> None:
    """
    读取环境报告，安装基础 Python 依赖。
    :param assume_yes: True 则不交互，直接安装
    :param cpu_only:   预留参数（跳过 CUDA 相关），首轮无实际分支
    """
    report = run_env_check(save_json=True)
    missing = []
    for spec in PIP_TARGETS:
        # 简易判断：如果包名在 REQUIRED_PY_PKGS 列表中缺失则列入安装
        # 为稳妥，首轮直接安装 PIP_TARGETS 覆盖升级
        missing.append(spec)

    if not missing:
        print("[green]No missing Python packages detected.[/green]")
        return

    print(f"[yellow]Will install/upgrade: {missing}[/yellow]")
    if not assume_yes:
        ans = input("Proceed with installation? [y/N]: ").strip().lower()
        if ans != "y":
            print("[red]Aborted by user.[/red]")
            return

    _pip_install(missing)
    print("[green]Dependencies installed/updated.[/green]")
