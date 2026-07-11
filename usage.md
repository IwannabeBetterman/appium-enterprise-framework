# 框架使用指南

> 本文档聚焦**如何用框架写测试**，侧重开发流程与 API 说明。  
> 环境安装、CI/CD、Docker 部署请参阅 [README.md](README.md)。

## 框架概览

本框架采用 **Page Object Model（POM）** 分层，测试代码不直接操作定位器，而是通过 Page 类封装业务动作：

```
测试用例 (tests/)
    ↓ 调用业务方法
Page Object (pages/)
    ↓ 使用逻辑键名
BasePage + LocatorResolver
    ↓ 解析 YAML 定位器
Appium WebDriver
```

核心模块职责：

| 模块 | 路径 | 职责 |
|------|------|------|
| 配置加载 | `core/config_loader.py` | 合并 .env、环境 YAML、Capabilities |
| Driver 管理 | `core/driver_manager.py` | 创建 / 销毁 Session，重启 App |
| 平台枚举 | `core/platform.py` | 统一 Android / iOS 标识 |
| 日志 | `core/logger.py` | loguru 控制台 + 文件双输出 |
| 页面基类 | `pages/base_page.py` | click、input_text、is_displayed 等原子操作 |
| 定位器解析 | `utils/locator_resolver.py` | YAML 键名 → AppiumBy 元组 |
| 等待工具 | `utils/wait_utils.py` | 显式等待封装 |
| 手势工具 | `utils/gesture_utils.py` | 滑动、点击、返回键 |
| 截图工具 | `utils/screenshot_utils.py` | 截图并附加 Allure |
| 测试基础设施 | `tests/conftest.py` | Fixture、失败截图、Allure 环境 |

## 一次完整测试的执行流程

```mermaid
sequenceDiagram
    participant Pytest
    participant Conftest
    participant ConfigLoader
    participant DriverManager
    participant Page
    participant Appium

    Pytest->>Conftest: 解析 --platform / --env / --device
    Conftest->>ConfigLoader: 加载配置
    Conftest->>DriverManager: start_driver()
    DriverManager->>Appium: webdriver.Remote()
    Pytest->>Page: login_page.login(...)
    Page->>Appium: 查找元素并交互
    Pytest->>Pytest: assert 结果
    Note over Conftest: 失败时自动截图
    Conftest->>DriverManager: quit_driver()
```

1. pytest 启动，读取 CLI 参数（`--platform`、`--env`、`--device`）
2. `ConfigLoader` 加载 `config/environments.yaml` 和 `config/capabilities/{platform}.yaml`
3. `DriverManager` 连接 Appium Server，创建 Session
4. 测试函数通过 fixture 获得 `login_page` 等 Page 实例
5. Page 方法内部通过 YAML 定位器操作 UI
6. 用例结束（无论成败），`quit_driver()` 关闭 Session
7. 若断言失败，自动截图并写入 Allure

## 快速运行

```bash
# 启动 Appium（另开终端）
appium

# 跑 Android 登录用例
pytest tests/android/test_login.py --platform=android --env=dev -v

# 跑 smoke 标记的用例
pytest tests/android/ --platform=android -m smoke -v

# 查看报告
allure serve reports/allure-results
```

## 配置体系

### 三层配置与优先级

```
CLI 参数（--platform, --env, --device）
    ↓ 覆盖
.env 环境变量
    ↓ 覆盖
YAML 默认值
```

### 1. 环境配置 `config/environments.yaml`

控制 Appium 地址和等待时间，通过 `--env=dev` 切换：

```yaml
dev:
  appium_server_url: "http://127.0.0.1:4723"
  implicit_wait: 10    # driver 隐式等待（秒）
  explicit_wait: 30    # Page 显式等待默认值（秒）
```

### 2. Capabilities `config/capabilities/`

每个平台一个文件，定义被测 App 与设备信息：

```yaml
# android.yaml
platformName: Android
automationName: UiAutomator2
deviceName: emulator-5554
appPackage: com.example.app
appActivity: .MainActivity
noReset: true
```

`--device=xxx` 会覆盖 YAML 中的 `deviceName`，多设备并行时每个 worker 指定不同设备。

### 3. 定位器 `config/locators/`

逻辑键名与平台定位策略分离，Page 代码中只使用键名：

```yaml
# login.yaml
username_input:
  android: { strategy: id, value: "com.example:id/username" }
  ios:     { strategy: accessibility_id, value: "usernameField" }

login_button:
  android: { strategy: id, value: "com.example:id/login" }
  ios:     { strategy: accessibility_id, value: "loginButton" }
```

支持的 `strategy`：

| strategy | 适用平台 | 说明 |
|----------|----------|------|
| `id` | Android | resource-id |
| `accessibility_id` | 双平台 | 推荐优先使用 |
| `xpath` | 双平台 | 灵活但较慢 |
| `class_name` | 双平台 | 类名定位 |
| `android_uiautomator` | Android | UiSelector 表达式 |
| `ios_predicate` | iOS | NSPredicate 字符串 |
| `ios_class_chain` | iOS | iOS Class Chain |

## 编写 Page Object

### 步骤

1. 在 `config/locators/` 新建 YAML（如 `profile.yaml`）
2. 在 `pages/android/` 或 `pages/ios/` 创建 Page 类
3. 设置 `LOCATOR_FILE` 指向 YAML 文件名（不含扩展名）
4. 用 `@allure.step` 装饰业务方法

### 示例

```python
# pages/android/profile_page.py
import allure
from appium.webdriver.webdriver import WebDriver
from core.platform import Platform
from pages.base_page import BasePage

class AndroidProfilePage(BasePage):
    LOCATOR_FILE = "profile"

    def __init__(self, driver: WebDriver, explicit_wait: int = 30) -> None:
        super().__init__(driver, Platform.ANDROID, explicit_wait)

    @allure.step("Open settings")
    def open_settings(self) -> None:
        self.click("settings_button")

    @allure.step("Get display name")
    def get_display_name(self) -> str:
        return self.get_text("display_name_label")
```

### BasePage 可用方法

| 方法 | 说明 |
|------|------|
| `click(key, timeout=None)` | 等待可点击后点击 |
| `input_text(key, text, timeout=None)` | 清空并输入文本 |
| `get_text(key, timeout=None)` | 获取元素文本 |
| `find(key, timeout=None)` | 返回 WebElement |
| `is_displayed(key, timeout=None)` | 是否可见，超时返回 False |
| `wait_until_invisible(key, timeout=None)` | 等待元素消失 |
| `press_back()` | Android 返回键 |

`timeout` 不传时使用 `environments.yaml` 中的 `explicit_wait`。

### 使用可复用组件

```python
from components.alert_dialog import AlertDialog

class OrderPage(BasePage):
    def submit_order(self) -> None:
        self.click("submit_button")
        dialog = AlertDialog(self.driver, self.platform, self.wait_utils.timeout)
        dialog.wait_for_loading_complete()
```

## 编写测试用例

### 步骤

1. 在 `tests/conftest.py` 添加 Page fixture（若尚未存在）
2. 在 `tests/android/` 或 `tests/ios/` 编写测试类
3. 用 `pytest.mark` 打标签（`smoke`、`android` 等）

### 添加 Page Fixture

```python
# tests/conftest.py
from pages.android.profile_page import AndroidProfilePage

@pytest.fixture(scope="function")
def profile_page(driver_manager, config_loader):
    runtime = config_loader.get_runtime_config()
    return AndroidProfilePage(
        driver_manager.driver,
        explicit_wait=runtime["explicit_wait"],
    )
```

### 测试示例

```python
# tests/android/test_profile.py
import allure
import pytest

@allure.feature("Profile")
@pytest.mark.android
@pytest.mark.smoke
class TestProfile:
    def test_display_name_visible(self, profile_page):
        name = profile_page.get_display_name()
        assert name != ""

    def test_open_settings(self, profile_page):
        profile_page.open_settings()
        assert profile_page.is_displayed("settings_title")
```

### 直接使用 Driver

需要低层 API 时注入 `driver` 或 `driver_manager` fixture：

```python
def test_restart_app(driver_manager):
    driver_manager.restart_app()
    assert driver_manager.driver.current_package == "com.example.app"
```

## 常用运行方式

```bash
# 指定文件
pytest tests/android/test_login.py -v

# 按标记过滤
pytest -m smoke -v
pytest -m "android and not slow" -v

# 指定设备（多设备并行时每个 worker 传不同值）
pytest tests/android/ --platform=android --device=emulator-5556 -v

# 并行（每台设备对应一个 worker）
pytest tests/android/ --platform=android -n 2 -v

# 失败重试
pytest tests/android/ --reruns 2 --reruns-delay 3 -v

# 切换环境
pytest tests/android/ --env=staging -v
```

## 调试技巧

### 查看定位器解析结果

日志级别设为 `DEBUG`（在 `.env` 中 `LOG_LEVEL=DEBUG`），`BasePage.find()` 会输出解析后的定位元组。

### 手动截图

```python
from utils.screenshot_utils import ScreenshotUtils

def test_something(driver):
    # ... 操作 ...
    ScreenshotUtils(driver).attach_to_allure("debug_step")
```

### 手势操作

通过 Page 实例访问 `gesture_utils`：

```python
def test_scroll_list(login_page):
    login_page.gesture_utils.swipe_up()
```

### 定位器排错

1. 用 Appium Inspector 确认元素属性
2. 检查 YAML 中 `strategy` 和 `value` 是否与当前平台匹配
3. 确认 `LOCATOR_FILE` 是否指向正确的 YAML 文件
4. 页面加载慢时增大 `explicit_wait` 或在方法中传入更大的 `timeout`

## 扩展指南

### 新增平台共用 Page

Android 与 iOS 的 Page 通常分开维护（`pages/android/`、`pages/ios/`），共享同一套 YAML 定位器。fixture 中按 `config_loader.platform` 分支返回对应实例。

### 新增环境

在 `config/environments.yaml` 添加新段落，运行时 `--env=新环境名` 即可。

### 自定义等待条件

```python
from selenium.webdriver.support import expected_conditions as EC

def test_custom_wait(driver):
    wait_utils = WaitUtils(driver, timeout=15)
    wait_utils.wait_until(
        lambda d: d.current_activity.endswith("MainActivity"),
        message="MainActivity not reached",
    )
```

## 与 README 的分工

| 内容 | 文档 |
|------|------|
| 环境安装、Appium 驱动、JDK/SDK | [README.md](README.md) |
| 目录结构、CLI 参数表 | [README.md](README.md) |
| Jenkins / Docker CI | [README.md](README.md) |
| 常见问题排查 | [README.md](README.md) |
| **开发流程、配置用法、API 说明** | **本文档 (usage.md)** |
| **Page / 用例编写示例** | **本文档 (usage.md)** |
| **框架执行流程与扩展** | **本文档 (usage.md)** |
