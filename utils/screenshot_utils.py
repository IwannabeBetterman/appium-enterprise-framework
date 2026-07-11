from datetime import datetime
from pathlib import Path

import allure
from appium.webdriver.webdriver import WebDriver
from loguru import logger

SCREENSHOT_DIR = Path(__file__).resolve().parent.parent / "reports" / "screenshots"
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


class ScreenshotUtils:
    def __init__(self, driver: WebDriver) -> None:
        self.driver = driver

    def take_screenshot(self, name: str | None = None) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name or 'screenshot'}_{timestamp}.png"
        filepath = SCREENSHOT_DIR / filename
        self.driver.save_screenshot(str(filepath))
        logger.info("Screenshot saved: {}", filepath)
        return filepath

    def attach_to_allure(self, name: str | None = None) -> Path:
        filepath = self.take_screenshot(name)
        with open(filepath, "rb") as f:
            allure.attach(
                f.read(),
                name=name or "Screenshot",
                attachment_type=allure.attachment_type.PNG,
            )
        return filepath
