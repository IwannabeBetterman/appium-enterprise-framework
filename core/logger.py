"""日志初始化 — 配置 loguru 同时输出到控制台与按日轮转的文件。"""

import sys
from pathlib import Path

from loguru import logger

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)


def setup_logger(level: str = "INFO") -> None:
    """
    初始化全局 logger。

    - stderr：彩色格式，便于本地调试
    - logs/appium_{date}.log：按日轮转，保留 30 天
    """
    logger.remove()
    logger.add(
        sys.stderr,
        level=level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>",
    )
    logger.add(
        LOG_DIR / "appium_{time:YYYY-MM-DD}.log",
        level=level,
        rotation="00:00",
        retention="30 days",
        encoding="utf-8",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )


# 模块导入时以默认 INFO 级别初始化，conftest 会在 session 开始时按配置重新设置
setup_logger()
