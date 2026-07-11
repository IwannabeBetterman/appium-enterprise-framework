"""显式等待工具 — 封装 WebDriverWait 常用条件，供 BasePage 调用。"""

from typing import Callable

from appium.webdriver.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.remote.webelement import WebElement
from loguru import logger


class WaitUtils:
    def __init__(self, driver: WebDriver, timeout: int = 30) -> None:
        self.driver = driver
        self.timeout = timeout  # 默认超时，来自 environments.yaml 的 explicit_wait

    def wait_for_element(
        self,
        locator: tuple[str, str],
        timeout: int | None = None,
    ) -> WebElement:
        """等待元素出现在 DOM 中（不要求可见）。"""
        wait_timeout = timeout or self.timeout
        logger.debug("Waiting for element: {}", locator)
        return WebDriverWait(self.driver, wait_timeout).until(
            EC.presence_of_element_located(locator)
        )

    def wait_for_clickable(
        self,
        locator: tuple[str, str],
        timeout: int | None = None,
    ) -> WebElement:
        """等待元素可见且可点击，适用于 click 前的安全检查。"""
        wait_timeout = timeout or self.timeout
        logger.debug("Waiting for clickable element: {}", locator)
        return WebDriverWait(self.driver, wait_timeout).until(
            EC.element_to_be_clickable(locator)
        )

    def wait_for_visible(
        self,
        locator: tuple[str, str],
        timeout: int | None = None,
    ) -> WebElement:
        """等待元素可见（宽高均大于 0）。"""
        wait_timeout = timeout or self.timeout
        logger.debug("Waiting for visible element: {}", locator)
        return WebDriverWait(self.driver, wait_timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def wait_for_invisible(
        self,
        locator: tuple[str, str],
        timeout: int | None = None,
    ) -> bool:
        """等待元素从 DOM 移除或不可见，常用于等待 Loading 消失。"""
        wait_timeout = timeout or self.timeout
        logger.debug("Waiting for invisible element: {}", locator)
        return WebDriverWait(self.driver, wait_timeout).until(
            EC.invisibility_of_element_located(locator)
        )

    def wait_until(
        self,
        condition: Callable[[WebDriver], bool],
        timeout: int | None = None,
        message: str = "Condition not met",
    ) -> bool:
        """自定义条件等待，超时时返回 False 而非抛异常。"""
        wait_timeout = timeout or self.timeout
        try:
            WebDriverWait(self.driver, wait_timeout).until(condition)
            return True
        except TimeoutException:
            logger.warning("Wait condition timed out: {}", message)
            return False
