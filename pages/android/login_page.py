import allure
from appium.webdriver.webdriver import WebDriver

from core.platform import Platform
from pages.base_page import BasePage


class AndroidLoginPage(BasePage):
    LOCATOR_FILE = "login"

    def __init__(self, driver: WebDriver, explicit_wait: int = 30) -> None:
        super().__init__(driver, Platform.ANDROID, explicit_wait)

    @allure.step("Login with username: {username}")
    def login(self, username: str, password: str) -> None:
        self.input_text("username_input", username)
        self.input_text("password_input", password)
        self.click("login_button")

    @allure.step("Check login success")
    def is_login_successful(self) -> bool:
        return self.is_displayed("welcome_message")

    @allure.step("Get error message")
    def get_error_message(self) -> str:
        return self.get_text("error_message")
