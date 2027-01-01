"""项目通用工具：配置读取、路径处理、JSON 与难度工具"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def load_config() -> dict:
    config_path = ROOT / "config.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f) or {}
    config["project"]["root"] = str(ROOT)
    return config


def get_abs_path(path_value: str | os.PathLike) -> Path:
    """相对路径统一相对于 pytorch 目录解析"""
    path = Path(path_value)
    if path.is_absolute():
        return path
    return (ROOT / path).resolve()


def ensure_dir(path_value: str | os.PathLike) -> Path:
    path = get_abs_path(path_value)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_json(data: Any, path: str | Path) -> None:
    path = get_abs_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_json(path: str | Path, default: Any = None) -> Any:
    path = get_abs_path(path)
    if not path.exists():
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def rating_to_diff(rating: float) -> float:
    """难度归一化：rating 1000~2200 映射到 [0,1]"""
    value = (float(rating or 1000) - 1000.0) / 1200.0
    return max(0.0, min(1.0, value))


def rating_to_level(rating: float) -> str:
    rating = int(rating or 0)
    if rating <= 1400:
        return "easy"
    if rating <= 1800:
        return "medium"
    return "hard"
