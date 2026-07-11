"""
定位器解析器 — 从 YAML 配置中按平台和逻辑键名解析出 Appium 定位元组。

YAML 格式示例（config/locators/login.yaml）：
    username_input:
      android: { strategy: id, value: "com.example:id/username" }
      ios:     { strategy: accessibility_id, value: "usernameField" }
"""

from pathlib import Path
from typing import Any

import yaml
from appium.webdriver.common.appiumby import AppiumBy

from core.platform import Platform

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOCATORS_DIR = PROJECT_ROOT / "config" / "locators"

# 策略名称（YAML 中填写）→ AppiumBy 常量的映射
STRATEGY_MAP = {
    "id": AppiumBy.ID,
    "accessibility_id": AppiumBy.ACCESSIBILITY_ID,
    "xpath": AppiumBy.XPATH,
    "class_name": AppiumBy.CLASS_NAME,
    "android_uiautomator": AppiumBy.ANDROID_UIAUTOMATOR,
    "ios_predicate": AppiumBy.IOS_PREDICATE,
    "ios_class_chain": AppiumBy.IOS_CLASS_CHAIN,
}


class LocatorResolver:
    def __init__(self, platform: Platform) -> None:
        self.platform = platform
        self._cache: dict[str, dict[str, Any]] = {}  # 按文件缓存，避免重复 IO

    def resolve(self, locator_file: str, locator_key: str) -> tuple[str, str]:
        """
        解析定位器。

        Args:
            locator_file: 不含扩展名的 YAML 文件名，如 "login"
            locator_key:  YAML 中的键名，如 "username_input"

        Returns:
            (strategy, value) 元组，可直接传给 WebDriverWait
        """
        locators = self._load_locator_file(locator_file)
        if locator_key not in locators:
            raise KeyError(f"Locator key '{locator_key}' not found in '{locator_file}.yaml'")

        entry = locators[locator_key]
        platform_key = self.platform.value
        if platform_key not in entry:
            raise KeyError(
                f"Locator '{locator_key}' has no definition for platform '{platform_key}'"
            )

        spec = entry[platform_key]
        strategy = spec["strategy"]
        value = spec["value"]
        if strategy not in STRATEGY_MAP:
            raise ValueError(f"Unsupported locator strategy: {strategy}")
        return STRATEGY_MAP[strategy], value

    def _load_locator_file(self, locator_file: str) -> dict[str, Any]:
        if locator_file not in self._cache:
            path = LOCATORS_DIR / f"{locator_file}.yaml"
            with open(path, encoding="utf-8") as f:
                self._cache[locator_file] = yaml.safe_load(f) or {}
        return self._cache[locator_file]
