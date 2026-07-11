import allure
import pytest


@allure.feature("Login")
@allure.story("Successful Login")
@pytest.mark.android
@pytest.mark.smoke
class TestAndroidLogin:
    @allure.title("Login with valid credentials")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_login_success(self, login_page):
        login_page.login("user@example.com", "password123")
        assert login_page.is_login_successful(), "Welcome message should be displayed after login"

    @allure.title("Login with invalid credentials shows error")
    @allure.severity(allure.severity_level.NORMAL)
    def test_login_failure(self, login_page):
        login_page.login("invalid@example.com", "wrongpassword")
        assert login_page.is_displayed("error_message"), "Error message should be displayed"

    @allure.title("Login page elements are visible")
    @allure.severity(allure.severity_level.NORMAL)
    def test_login_page_elements(self, login_page):
        assert login_page.is_displayed("username_input"), "Username input should be visible"
        assert login_page.is_displayed("password_input"), "Password input should be visible"
        assert login_page.is_displayed("login_button"), "Login button should be visible"
