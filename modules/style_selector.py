# -*- coding: utf-8 -*-
"""
风格选择/参数装载：从 TOML 读取风格列表；解析用户选择。
"""
import toml
from typing import Dict, Any, Tuple


def load_styles(toml_path: str) -> Dict[str, Any]:
    """加载 TOML 配置，返回 styles dict。"""
    data = toml.load(toml_path)
    # 约定结构：data["styles"][style_name] = {params...}
    return data.get("styles", {})


def resolve_style(styles: Dict[str, Any], requested: str) -> Tuple[str, Dict[str, Any]]:
    """
    将用户输入的风格名解析为配置。
    若不存在则抛出异常并提示可选项。
    """
    if requested not in styles:
        available = ", ".join(sorted(styles.keys()))
        raise KeyError(f"Unknown style '{requested}'. Available: {available}")
    return requested, styles[requested]
