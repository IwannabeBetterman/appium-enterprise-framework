import json
from pathlib import Path

import allure
import pytest
from loguru import logger

from core.config_loader import ConfigLoader
from core.driver_manager import DriverManager
from core.logger import setup_logger
from core.platform import Platform
from pages.android.home_page import AndroidHomePage
from pages.android.login_page import AndroidLoginPage
from pages.ios.login_page import IOSLoginPage
from utils.screenshot_utils import ScreenshotUtils

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ALLURE_RESULTS_DIR = PROJECT_ROOT / "reports" / "allure-results"


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--platform", action="store", default=None, help="Target platform: android | ios")
    parser.addoption("--env", action="store", default=None, help="Environment: dev | staging")
    parser.addoption("--device", action="store", default=None, help="Override device name")


@pytest.fixture(scope="session")
def platform(request: pytest.FixtureRequest) -> Platform:
    platform_value = request.config.getoption("--platform")
    return Platform.from_string(platform_value or "android")


@pytest.fixture(scope="session")
def env_name(request: pytest.FixtureRequest) -> str:
    return request.config.getoption("--env") or "dev"


@pytest.fixture(scope="session")
def device_override(request: pytest.FixtureRequest) -> str | None:
    return request.config.getoption("--device")


@pytest.fixture(scope="session")
def config_loader(platform: Platform, env_name: str, device_override: str | None) -> ConfigLoader:
    return ConfigLoader(platform=platform, env=env_name, device=device_override)


@pytest.fixture(scope="session", autouse=True)
def configure_logging(config_loader: ConfigLoader) -> None:
    from core.config_loader import FrameworkSettings

    settings = FrameworkSettings()
    setup_logger(settings.log_level)


@pytest.fixture(scope="function")
def driver_manager(config_loader: ConfigLoader) -> DriverManager:
    manager = DriverManager(config_loader)
    manager.start_driver()
    yield manager
    manager.quit_driver()


@pytest.fixture(scope="function")
def driver(driver_manager: DriverManager):
    return driver_manager.driver


@pytest.fixture(scope="function")
def login_page(driver_manager: DriverManager, config_loader: ConfigLoader):
    driver = driver_manager.driver
    runtime = config_loader.get_runtime_config()
    explicit_wait = runtime["explicit_wait"]

    if config_loader.platform.is_android:
        return AndroidLoginPage(driver, explicit_wait)
    return IOSLoginPage(driver, explicit_wait)


@pytest.fixture(scope="function")
def home_page(driver_manager: DriverManager, config_loader: ConfigLoader):
    driver = driver_manager.driver
    runtime = config_loader.get_runtime_config()
    caps = runtime["capabilities"]
    explicit_wait = runtime["explicit_wait"]

    if config_loader.platform.is_android:
        return AndroidHomePage(
            driver=driver,
            expected_package=caps.get("appPackage", ""),
            expected_activity=caps.get("appActivity", ""),
            explicit_wait=explicit_wait,
        )
    raise pytest.skip("Home page test is only implemented for Android")


@pytest.fixture(scope="function", autouse=True)
def capture_screenshot_on_failure(request: pytest.FixtureRequest, driver_manager: DriverManager):
    yield
    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        try:
            screenshot = ScreenshotUtils(driver_manager.driver)
            screenshot.attach_to_allure(name=f"failure_{request.node.name}")
            logger.error("Test failed, screenshot captured: {}", request.node.name)
        except Exception as exc:
            logger.warning("Failed to capture screenshot: {}", exc)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture(scope="session", autouse=True)
def allure_environment(
    platform: Platform,
    env_name: str,
    config_loader: ConfigLoader,
) -> None:
    ALLURE_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    runtime = config_loader.get_runtime_config()
    caps = runtime["capabilities"]

    env_props = {
        "Platform": platform.value,
        "Environment": env_name,
        "Appium Server": runtime["appium_server_url"],
        "Device": caps.get("deviceName", "N/A"),
    }
    if platform.is_android:
        env_props["App Package"] = caps.get("appPackage", "N/A")
    else:
        env_props["Bundle ID"] = caps.get("bundleId", "N/A")

    env_file = ALLURE_RESULTS_DIR / "environment.properties"
    with open(env_file, "w", encoding="utf-8") as f:
        for key, value in env_props.items():
            f.write(f"{key}={value}\n")

    categories = [
        {
            "name": "Element Not Found",
            "matchedStatuses": ["failed", "broken"],
            "messageRegex": ".*NoSuchElement.*|.*TimeoutException.*",
        },
        {
            "name": "Session Error",
            "matchedStatuses": ["broken"],
            "messageRegex": ".*session not created.*|.*SessionNotCreated.*",
        },
    ]
    categories_file = ALLURE_RESULTS_DIR / "categories.json"
    with open(categories_file, "w", encoding="utf-8") as f:
        json.dump(categories, f, indent=2)

    logger.info("Allure environment configured: {}", env_props)
