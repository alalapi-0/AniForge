# -*- coding: utf-8 -*-
"""
AniForge 主程序入口。
提供三个子命令：
  - check  : 运行环境检测，生成 env_report.json
  - fix    : 一键补齐依赖（可加 --yes 静默安装）
  - dryrun : 干跑流程（不做真实推理），验证模块协同
"""
import argparse  # 解析命令行参数
from modules.env_check import run_env_check  # 导入环境检测函数
from modules.bootstrap_env import bootstrap  # 导入一键补齐函数
from modules.input_loader import probe_input  # 导入输入探测函数
from modules.style_selector import load_styles, resolve_style  # 风格加载与解析
from modules.style_transfer import simulate_transfer  # 占位风格转换
from modules.output_manager import plan_output_path  # 输出路径规划


def cmd_check(args: argparse.Namespace) -> None:
    """执行环境检测子命令。"""
    run_env_check(save_json=True)


def cmd_fix(args: argparse.Namespace) -> None:
    """执行环境修复子命令。"""
    bootstrap(assume_yes=args.yes, cpu_only=args.cpu_only)


def cmd_dryrun(args: argparse.Namespace) -> None:
    """执行干跑，串联各模块但不做真实推理。"""
    # 1) 读取风格配置
    styles = load_styles("configs/styles.toml")
    # 2) 解析用户选择的风格参数（若未提供，给出可选项提示）
    style_name, style_cfg = resolve_style(styles, args.style)
    # 3) 探测输入媒体（图片/视频），提取元信息
    media_info = probe_input(args.input)
    # 4) 规划输出路径（不真正写媒体，仅展示路径与命名）
    out_path = plan_output_path(args.output, style_name)
    # 5) 模拟风格转换流程，打印关键步骤
    simulate_transfer(media_info, style_name, style_cfg, out_path, dryrun=True)


def build_parser() -> argparse.ArgumentParser:
    """构建命令行解析器。"""
    parser = argparse.ArgumentParser(prog="AniForge", description="Universal style animation engine (dry-run)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check", help="Run environment checks and write env_report.json")
    p_check.set_defaults(func=cmd_check)

    p_fix = sub.add_parser("fix", help="Auto-install missing dependencies")
    p_fix.add_argument("--yes", action="store_true", help="Install without interactive prompts")
    p_fix.add_argument("--cpu-only", action="store_true", help="Skip any CUDA-related suggestion")
    p_fix.set_defaults(func=cmd_fix)

    p_dry = sub.add_parser("dryrun", help="Run a dry pipeline without real inference")
    p_dry.add_argument("--input", required=True, help="Path to input image/video")
    p_dry.add_argument("--style", required=True, help="Target style name (see configs/styles.toml)")
    p_dry.add_argument("--output", required=True, help="Planned output path")
    p_dry.set_defaults(func=cmd_dryrun)

    return parser


if __name__ == "__main__":
    # 入口：解析参数并分派到对应子命令
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
