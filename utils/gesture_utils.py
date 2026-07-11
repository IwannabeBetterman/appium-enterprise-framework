"""手势操作工具 — 基于屏幕尺寸计算坐标的滑动、点击与返回键。"""

from appium.webdriver.webdriver import WebDriver
from loguru import logger


class GestureUtils:
    def __init__(self, driver: WebDriver) -> None:
        self.driver = driver

    def swipe_up(self, duration: int = 800) -> None:
        """从屏幕 80% 高度滑至 20%，模拟向上滚动。"""
        size = self.driver.get_window_size()
        start_x = size["width"] // 2
        start_y = int(size["height"] * 0.8)
        end_y = int(size["height"] * 0.2)
        self.driver.swipe(start_x, start_y, start_x, end_y, duration)
        logger.debug("Swiped up")

    def swipe_down(self, duration: int = 800) -> None:
        size = self.driver.get_window_size()
        start_x = size["width"] // 2
        start_y = int(size["height"] * 0.2)
        end_y = int(size["height"] * 0.8)
        self.driver.swipe(start_x, start_y, start_x, end_y, duration)
        logger.debug("Swiped down")

    def swipe_left(self, duration: int = 800) -> None:
        size = self.driver.get_window_size()
        start_x = int(size["width"] * 0.8)
        end_y = size["height"] // 2
        end_x = int(size["width"] * 0.2)
        self.driver.swipe(start_x, end_y, end_x, end_y, duration)
        logger.debug("Swiped left")

    def swipe_right(self, duration: int = 800) -> None:
        size = self.driver.get_window_size()
        start_x = int(size["width"] * 0.2)
        end_y = size["height"] // 2
        end_x = int(size["width"] * 0.8)
        self.driver.swipe(start_x, end_y, end_x, end_y, duration)
        logger.debug("Swiped right")

    def tap(self, x: int, y: int) -> None:
        """在指定像素坐标执行单击。"""
        self.driver.tap([(x, y)])
        logger.debug("Tapped at ({}, {})", x, y)

    def press_back(self) -> None:
        """触发 Android 系统返回键（driver.back）。"""
        self.driver.back()
        logger.debug("Pressed back button")
