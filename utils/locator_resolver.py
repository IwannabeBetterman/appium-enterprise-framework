from pathlib import Path
from typing import Any

import yaml
from appium.webdriver.webdriver import WebDriver
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from core.platform import Platform

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOCATORS_DIR = PROJECT_ROOT / "config" / "locators"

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
        self._cache: dict[str, dict[str, Any]] = {}

    def resolve(self, locator_file: str, locator_key: str) -> tuple[str, str]:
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
