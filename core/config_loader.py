from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

from core.platform import Platform

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"


class EnvironmentConfig(BaseModel):
    appium_server_url: str = "http://127.0.0.1:4723"
    implicit_wait: int = 10
    explicit_wait: int = 30


class FrameworkSettings(BaseSettings):
    appium_server_url: str = "http://127.0.0.1:4723"
    platform: str = "android"
    env: str = "dev"
    device: str | None = None
    log_level: str = "INFO"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


def _load_yaml(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


class ConfigLoader:
    def __init__(
        self,
        platform: Platform | str | None = None,
        env: str | None = None,
        device: str | None = None,
    ) -> None:
        self._settings = FrameworkSettings()
        self.platform = Platform.from_string(platform or self._settings.platform)
        self.env_name = env or self._settings.env
        self.device_override = device or self._settings.device

    @property
    def appium_server_url(self) -> str:
        env_config = self.get_environment_config()
        return env_config.appium_server_url or self._settings.appium_server_url

    def get_environment_config(self) -> EnvironmentConfig:
        env_file = CONFIG_DIR / "environments.yaml"
        all_envs = _load_yaml(env_file)
        env_data = all_envs.get(self.env_name, {})
        return EnvironmentConfig(**env_data)

    def get_capabilities(self) -> dict[str, Any]:
        caps_file = CONFIG_DIR / "capabilities" / f"{self.platform.value}.yaml"
        caps = _load_yaml(caps_file)
        if self.device_override:
            caps["deviceName"] = self.device_override
        return caps

    def get_runtime_config(self) -> dict[str, Any]:
        env_config = self.get_environment_config()
        return {
            "platform": self.platform.value,
            "env": self.env_name,
            "appium_server_url": self.appium_server_url,
            "implicit_wait": env_config.implicit_wait,
            "explicit_wait": env_config.explicit_wait,
            "capabilities": self.get_capabilities(),
        }
