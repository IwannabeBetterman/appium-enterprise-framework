import allure
import pytest


@allure.feature("Home")
@allure.story("App Launch")
@pytest.mark.android
@pytest.mark.smoke
class TestAndroidHome:
    @allure.title("Open app and verify home page")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_open_home_page(self, home_page):
        """启动 App 并验证当前处于主页（包名 + Activity）。"""
        assert home_page.is_home_page_open(), (
            f"Expected home page | package={home_page.expected_package} "
            f"activity={home_page.expected_activity} | "
            f"actual package={home_page.get_current_package()} "
            f"activity={home_page.get_current_activity()}"
        )
