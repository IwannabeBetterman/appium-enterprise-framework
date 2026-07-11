import allure
from appium.webdriver.webdriver import WebDriver

from core.platform import Platform
from pages.base_page import BasePage


class AlertDialog(BasePage):
    LOCATOR_FILE = "common"

    def __init__(self, driver: WebDriver, platform: Platform, explicit_wait: int = 30) -> None:
        super().__init__(driver, platform, explicit_wait)

    @allure.step("Check if loading spinner is visible")
    def is_loading(self) -> bool:
        return self.is_displayed("loading_spinner", timeout=5)

    @allure.step("Wait for loading to complete")
    def wait_for_loading_complete(self, timeout: int | None = None) -> bool:
        return self.wait_until_invisible("loading_spinner", timeout)

    @allure.step("Get toast message")
    def get_toast_message(self) -> str:
        return self.get_text("toast_message")
