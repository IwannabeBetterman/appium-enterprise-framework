"""Driver 生命周期管理 — 负责 Appium Session 的创建、销毁与应用重启。"""

from typing import Any

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions
from appium.webdriver.webdriver import WebDriver
from loguru import logger

from core.config_loader import ConfigLoader
from core.platform import Platform


class DriverManager:
    """
    Appium WebDriver 管理器。

    每个测试函数通过 conftest 的 fixture 获得独立 Session：
    start_driver() 在测试前调用，quit_driver() 在测试后自动清理。
    """

    def __init__(self, config: ConfigLoader) -> None:
        self._config = config
        self._driver: WebDriver | None = None
        self._runtime = config.get_runtime_config()

    @property
    def driver(self) -> WebDriver:
        if self._driver is None:
            raise RuntimeError("Driver is not started. Call start_driver() first.")
        return self._driver

    @property
    def platform(self) -> Platform:
        return self._config.platform

    def start_driver(self) -> WebDriver:
        """连接 Appium Server 并创建 Session，设置隐式等待。"""
        if self._driver is not None:
            logger.warning("Driver already started, returning existing session")
            return self._driver

        caps = self._runtime["capabilities"]
        server_url = self._runtime["appium_server_url"]
        options = self._build_options(caps)

        logger.info(
            "Starting Appium driver | platform={} server={} device={}",
            self.platform.value,
            server_url,
            caps.get("deviceName"),
        )
        self._driver = webdriver.Remote(command_executor=server_url, options=options)
        self._driver.implicitly_wait(self._runtime["implicit_wait"])
        logger.info("Appium driver started successfully")
        return self._driver

    def quit_driver(self) -> None:
        """关闭 Session 并释放资源。"""
        if self._driver is not None:
            logger.info("Quitting Appium driver")
            self._driver.quit()
            self._driver = None

    def restart_app(self) -> None:
        """通过 terminate + activate 重启被测应用，无需重建 Session。"""
        driver = self.driver
        caps = self._runtime["capabilities"]
        if self.platform.is_android:
            app_package = caps.get("appPackage")
            if app_package:
                driver.terminate_app(app_package)
                driver.activate_app(app_package)
        else:
            bundle_id = caps.get("bundleId")
            if bundle_id:
                driver.terminate_app(bundle_id)
                driver.activate_app(bundle_id)
        logger.info("App restarted")

    def _build_options(self, caps: dict[str, Any]) -> UiAutomator2Options | XCUITestOptions:
        """按平台选择 W3C Options 类，并将 YAML capabilities 逐项注入。"""
        if self.platform.is_android:
            options = UiAutomator2Options()
        else:
            options = XCUITestOptions()

        for key, value in caps.items():
            options.set_capability(key, value)
        return options
