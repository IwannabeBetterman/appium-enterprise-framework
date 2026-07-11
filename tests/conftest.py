"""
pytest 全局配置与 Fixture 定义。

Fixture 依赖链：
    platform / env_name / device_override
        → config_loader
            → driver_manager (function scope, 每用例独立 Session)
                → driver / login_page / home_page

自动执行的 fixture：
    - configure_logging：按 .env 设置日志级别
    - capture_screenshot_on_failure：用例失败时截图并附加到 Allure
    - allure_environment：写入 environment.properties 与 categories.json
"""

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
    """注册框架专用 CLI 参数，与 README 中的 --platform / --env / --device 对应。"""
    parser.addoption("--platform", action="store", default=None, help="Target platform: android | ios")
    parser.addoption("--env", action="store", default=None, help="Environment: dev | staging")
    parser.addoption("--device", action="store", default=None, help="Override device name")


@pytest.fixture(scope="session")
def platform(request: pytest.FixtureRequest) -> Platform:
    return Platform.from_string(request.config.getoption("--platform") or "android")


@pytest.fixture(scope="session")
def env_name(request: pytest.FixtureRequest) -> str:
    return request.config.getoption("--env") or "dev"


@pytest.fixture(scope="session")
def device_override(request: pytest.FixtureRequest) -> str | None:
    return request.config.getoption("--device")


@pytest.fixture(scope="session")
def config_loader(platform: Platform, env_name: str, device_override: str | None) -> ConfigLoader:
    """Session 级配置，整个测试运行期间平台与环境不变。"""
    return ConfigLoader(platform=platform, env=env_name, device=device_override)


@pytest.fixture(scope="session", autouse=True)
def configure_logging(config_loader: ConfigLoader) -> None:
    from core.config_loader import FrameworkSettings

    settings = FrameworkSettings()
    setup_logger(settings.log_level)


@pytest.fixture(scope="function")
def driver_manager(config_loader: ConfigLoader) -> DriverManager:
    """每个测试函数独立创建并销毁 Appium Session，保证用例隔离。"""
    manager = DriverManager(config_loader)
    manager.start_driver()
    yield manager
    manager.quit_driver()


@pytest.fixture(scope="function")
def driver(driver_manager: DriverManager):
    """直接暴露 WebDriver 实例，适合不经过 Page Object 的低层操作。"""
    return driver_manager.driver


@pytest.fixture(scope="function")
def login_page(driver_manager: DriverManager, config_loader: ConfigLoader):
    """按平台返回对应的 LoginPage 实例。"""
    driver = driver_manager.driver
    runtime = config_loader.get_runtime_config()
    explicit_wait = runtime["explicit_wait"]

    if config_loader.platform.is_android:
        return AndroidLoginPage(driver, explicit_wait)
    return IOSLoginPage(driver, explicit_wait)


@pytest.fixture(scope="function")
def home_page(driver_manager: DriverManager, config_loader: ConfigLoader):
    """Android 首页 Page，从 capabilities 注入期望的 package / activity。"""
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
    """测试结束后检查调用阶段是否失败，失败则自动截图。"""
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
    """将 setup / call / teardown 各阶段的报告对象挂到 item 上，供截图 fixture 读取。"""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture(scope="session", autouse=True)
def allure_environment(
    platform: Platform,
    env_name: str,
    config_loader: ConfigLoader,
) -> None:
    """在 Allure 报告中写入运行环境元数据与失败分类规则。"""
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
