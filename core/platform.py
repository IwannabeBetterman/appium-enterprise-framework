"""平台枚举模块 — 统一管理 Android / iOS 平台标识。"""

from enum import Enum


class Platform(str, Enum):
    """支持的目标平台，继承 str 以便与 YAML / CLI 字符串直接比较。"""

    ANDROID = "android"
    IOS = "ios"

    @classmethod
    def from_string(cls, value: str) -> "Platform":
        """将 CLI 参数或环境变量中的平台字符串解析为枚举值。"""
        normalized = value.lower().strip()
        for member in cls:
            if member.value == normalized:
                return member
        raise ValueError(f"Unsupported platform: {value}. Use 'android' or 'ios'.")

    @property
    def is_android(self) -> bool:
        return self == Platform.ANDROID

    @property
    def is_ios(self) -> bool:
        return self == Platform.IOS
