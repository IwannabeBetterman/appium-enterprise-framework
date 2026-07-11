"""
Page Object 基类 — 封装元素查找、交互与 Allure 步骤记录。

子类只需：
1. 设置 LOCATOR_FILE 指向 config/locators/ 下的 YAML 文件名
2. 实现业务方法（login、submit 等），内部调用 click / input_text 等原子操作
"""

import allure
from appium.webdriver.webdriver import WebDriver
from loguru import logger
from selenium.common.exceptions import NoSuchElementException, TimeoutException

from core.platform import Platform
from utils.gesture_utils import GestureUtils
from utils.locator_resolver import LocatorResolver
from utils.wait_utils import WaitUtils


class BasePage:
    # 子类覆盖此属性，对应 config/locators/{LOCATOR_FILE}.yaml
    LOCATOR_FILE: str = "common"

    def __init__(self, driver: WebDriver, platform: Platform, explicit_wait: int = 30) -> None:
        self.driver = driver
        self.platform = platform
        self.wait_utils = WaitUtils(driver, explicit_wait)
        self.gesture_utils = GestureUtils(driver)
        self.locator_resolver = LocatorResolver(platform)

    def _resolve(self, locator_key: str) -> tuple[str, str]:
        """将 YAML 中的逻辑键名解析为 (AppiumBy 策略, 定位值) 元组。"""
        return self.locator_resolver.resolve(self.LOCATOR_FILE, locator_key)

    @allure.step("Find element: {locator_key}")
    def find(self, locator_key: str, timeout: int | None = None):
        locator = self._resolve(locator_key)
        logger.debug("Finding element: {} -> {}", locator_key, locator)
        return self.wait_utils.wait_for_element(locator, timeout)

    @allure.step("Click: {locator_key}")
    def click(self, locator_key: str, timeout: int | None = None) -> None:
        locator = self._resolve(locator_key)
        element = self.wait_utils.wait_for_clickable(locator, timeout)
        element.click()
        logger.info("Clicked: {}", locator_key)

    @allure.step("Input text into: {locator_key}")
    def input_text(self, locator_key: str, text: str, timeout: int | None = None) -> None:
        element = self.find(locator_key, timeout)
        element.clear()
        element.send_keys(text)
        logger.info("Input text into {}: {}", locator_key, text)

    @allure.step("Get text from: {locator_key}")
    def get_text(self, locator_key: str, timeout: int | None = None) -> str:
        element = self.find(locator_key, timeout)
        text = element.text
        logger.info("Got text from {}: {}", locator_key, text)
        return text

    @allure.step("Check if displayed: {locator_key}")
    def is_displayed(self, locator_key: str, timeout: int | None = None) -> bool:
        """等待元素可见，超时或不存在时返回 False 而非抛异常。"""
        try:
            locator = self._resolve(locator_key)
            self.wait_utils.wait_for_visible(locator, timeout)
            return True
        except (TimeoutException, NoSuchElementException):
            logger.debug("Element not displayed: {}", locator_key)
            return False

    @allure.step("Wait until invisible: {locator_key}")
    def wait_until_invisible(self, locator_key: str, timeout: int | None = None) -> bool:
        locator = self._resolve(locator_key)
        return self.wait_utils.wait_for_invisible(locator, timeout)

    def press_back(self) -> None:
        """Android 返回键；iOS 无物理返回键，需改用导航栏按钮。"""
        if self.platform.is_android:
            self.gesture_utils.press_back()
        else:
            logger.warning("press_back is not supported on iOS, use navigation bar instead")
