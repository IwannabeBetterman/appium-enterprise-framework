from enum import Enum


class Platform(str, Enum):
    ANDROID = "android"
    IOS = "ios"

    @classmethod
    def from_string(cls, value: str) -> "Platform":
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
