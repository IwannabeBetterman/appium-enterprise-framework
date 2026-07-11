import allure
from appium.webdriver.webdriver import WebDriver
from loguru import logger

from core.platform import Platform
from pages.base_page import BasePage


class AndroidHomePage(BasePage):
    LOCATOR_FILE = "home"

    def __init__(
        self,
        driver: WebDriver,
        expected_package: str,
        expected_activity: str,
        explicit_wait: int = 30,
    ) -> None:
        super().__init__(driver, Platform.ANDROID, explicit_wait)
        self.expected_package = expected_package
        self.expected_activity = expected_activity

    @allure.step("Get current package")
    def get_current_package(self) -> str:
        package = self.driver.current_package
        logger.info("Current package: {}", package)
        return package

    @allure.step("Get current activity")
    def get_current_activity(self) -> str:
        activity = self.driver.current_activity
        logger.info("Current activity: {}", activity)
        return activity

    @allure.step("Verify home page is open")
    def is_home_page_open(self) -> bool:
        package = self.get_current_package()
        activity = self.get_current_activity()

        package_ok = package == self.expected_package
        activity_ok = (
            activity == self.expected_activity
            or activity.endswith(self.expected_activity.split(".")[-1])
            or self.expected_activity.endswith(activity.lstrip("."))
        )

        logger.info(
            "Home page check | package_ok={} activity_ok={}",
            package_ok,
            activity_ok,
        )
        return package_ok and activity_ok
