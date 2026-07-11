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
        self.timeout = timeout

    def wait_for_element(
        self,
        locator: tuple[str, str],
        timeout: int | None = None,
    ) -> WebElement:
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
        wait_timeout = timeout or self.timeout
        try:
            WebDriverWait(self.driver, wait_timeout).until(condition)
            return True
        except TimeoutException:
            logger.warning("Wait condition timed out: {}", message)
            return False
