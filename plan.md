# 企业级 Appium 自动化框架 — 开发计划

## 1. 项目背景与目标

本项目旨在构建一套基于 **Python + Appium 2.x** 的企业级原生 App 自动化测试框架，覆盖 **Android** 与 **iOS** 双平台，支持本地真机/模拟器执行。

### 已确认约束

| 项 | 选择 |
|----|------|
| 开发语言 | Python 3.10+ |
| 自动化工具 | Appium 2.x + Appium-Python-Client |
| 被测 App | 原生 App（Android Kotlin/Java + iOS Swift/ObjC） |
| 执行环境 | 本地真机 / 模拟器 |

### 框架目标

- 双平台统一 API，平台差异通过配置与策略模式隔离
- Page Object Model（POM）+ 组件化设计
- 可配置、可扩展、可并行、可观测（日志 + Allure 报告）
- 企业级工程规范（类型提示、分层架构、CI 就绪结构）

---

## 2. 技术栈与版本要求

### 通用依赖

| 组件 | 版本要求 |
|------|----------|
| Python | >= 3.10 |
| Node.js | >= 18（Appium 2 安装需要） |
| Appium Server | 2.x |
| Appium-Python-Client | >= 3.2.0 |
| pytest | >= 8.0 |
| allure-pytest | >= 2.13 |

### Android 环境

- JDK 11+
- Android SDK + platform-tools（adb）
- Appium 驱动：`appium driver install uiautomator2`
- 模拟器或 USB 调试真机

### iOS 环境（需 macOS）

- Xcode + Command Line Tools
- Appium 驱动：`appium driver install xcuitest`
- ios-deploy / libimobiledevice（真机调试）
- WebDriverAgent 由 Appium 自动管理

---

## 3. 架构设计

```mermaid
flowchart TB
    subgraph testLayer [Test Layer]
        Tests[tests/]
        Conftest[conftest.py fixtures]
    end

    subgraph pageLayer [Page Layer]
        BasePage[BasePage]
        AndroidPages[pages/android/]
        IOSPages[pages/ios/]
        Components[components/]
    end

    subgraph coreLayer [Core Layer]
        DriverMgr[DriverManager]
        ConfigLoader[ConfigLoader]
        PlatformFactory[PlatformFactory]
        Logger[Logger]
    end

    subgraph utilLayer [Utils Layer]
        WaitUtils[wait/gesture/screenshot]
        LocatorStrategy[LocatorStrategy]
    end

    subgraph configLayer [Config Layer]
        EnvYaml[config/environments.yaml]
        CapsYaml[config/capabilities/]
        LocatorsYaml[config/locators/]
    end

    Tests --> Conftest
    Conftest --> DriverMgr
    Tests --> BasePage
    BasePage --> AndroidPages
    BasePage --> IOSPages
    BasePage --> Components
    BasePage --> WaitUtils
    DriverMgr --> ConfigLoader
    DriverMgr --> PlatformFactory
    ConfigLoader --> EnvYaml
    ConfigLoader --> CapsYaml
    BasePage --> LocatorStrategy
    LocatorStrategy --> LocatorsYaml
    DriverMgr --> Logger
```

### 分层职责

| 层级 | 职责 |
|------|------|
| **config/** | 环境、Capabilities、定位器 YAML 配置，支持 dev/staging 切换 |
| **core/** | Driver 生命周期、配置加载、平台识别、统一日志 |
| **pages/** | POM 页面类；Android/iOS 各自继承 BasePage，共享业务接口 |
| **components/** | 可复用 UI 组件（TabBar、Dialog、Toast 等） |
| **utils/** | 显式等待、手势、截图、断言辅助 |
| **tests/** | 纯测试逻辑，不含定位细节 |
| **reports/** + **logs/** | Allure 报告与运行日志 |

---

## 4. 目录结构

```
demo1/
├── README.md
├── plan.md
├── requirements.txt
├── pyproject.toml
├── pytest.ini
├── .gitignore
├── .env.example
├── config/
│   ├── environments.yaml
│   ├── capabilities/
│   │   ├── android.yaml
│   │   └── ios.yaml
│   └── locators/
│       ├── login.yaml
│       └── common.yaml
├── core/
│   ├── config_loader.py
│   ├── driver_manager.py
│   ├── platform.py
│   └── logger.py
├── pages/
│   ├── base_page.py
│   ├── android/
│   │   └── login_page.py
│   └── ios/
│       └── login_page.py
├── components/
│   └── alert_dialog.py
├── utils/
│   ├── wait_utils.py
│   ├── gesture_utils.py
│   ├── screenshot_utils.py
│   └── locator_resolver.py
├── tests/
│   ├── conftest.py
│   ├── android/
│   │   └── test_login.py
│   └── ios/
│       └── test_login.py
├── scripts/
│   └── generate_allure_report.sh
├── reports/
└── logs/
```

---

## 5. 双平台策略

### 5.1 Capabilities 分离

Android 与 iOS 各自维护独立的 capabilities YAML 文件，通过 CLI 参数 `--platform=android|ios` 或环境变量 `PLATFORM` 选择。

### 5.2 定位器策略（原生 App 优先）

| 优先级 | Android | iOS |
|--------|---------|-----|
| 1 | resource-id | accessibility id |
| 2 | content-desc | name / label |
| 3 | -android uiautomator | -ios predicate string |
| 4 | xpath（兜底） | xpath（兜底） |

定位器存于 YAML，由 `LocatorResolver` 按当前 platform 解析：

```yaml
username_input:
  android: { strategy: id, value: "com.example:id/username" }
  ios:     { strategy: accessibility_id, value: "usernameField" }
```

### 5.3 Page Object 跨平台接口

- `BasePage` 提供通用 find / click / input_text 操作
- Android/iOS 各自实现 LoginPage，暴露相同业务方法 `login(username, password)`
- 测试层通过 fixture 注入对应 platform 的 Page 实例，不感知平台差异

---

## 6. 核心模块设计

### DriverManager

- 读取 config → 构建 `UiAutomator2Options` / `XCUITestOptions`
- 支持 `--device` 覆盖 deviceName
- 提供 `start_driver()` / `quit_driver()` / `restart_app()`
- 测试失败时自动截图并 attach 到 Allure

### ConfigLoader

- 合并 environments.yaml + platform capabilities + CLI overrides
- Pydantic Model 校验必填字段
- 支持 `.env` 注入 Appium Server URL

### BasePage

- 封装 find / click / send_keys / get_text / is_displayed
- 集成显式等待 + Allure step + debug 日志
- 平台特有操作通过 PlatformMixin 扩展

### conftest.py Fixtures

| Fixture | Scope | 作用 |
|---------|-------|------|
| platform | session | 解析 CLI `--platform` |
| driver | function | 每用例独立 session，失败截图 |
| login_page | function | 按 platform 返回对应 Page 实例 |
| allure_environment | session | 写入设备/App 信息到报告 |

---

## 7. 开发阶段

### Phase 1 — 文档与脚手架

- 编写 plan.md 和 README.md
- 创建 requirements.txt、pyproject.toml、pytest.ini、.gitignore、.env.example
- 搭建目录结构与配置文件

### Phase 2 — 核心引擎

- 实现 ConfigLoader、DriverManager、Logger、Platform
- 实现 LocatorResolver、WaitUtils、ScreenshotUtils、GestureUtils
- 编写 tests/conftest.py 及 CLI 参数注册

### Phase 3 — Page Layer 与示例

- 实现 BasePage、AlertDialog 组件
- 实现 Login 示例 Page（Android + iOS）
- 编写 test_login.py 示例用例

### Phase 4 — 工程化增强

- 失败重试（pytest-rerunfailures）
- 并行执行（pytest-xdist）
- Allure 报告生成脚本

---

## 8. 扩展路线图

| 阶段 | 内容 |
|------|------|
| v1.1 | CI/CD 集成（GitHub Actions / Jenkins） |
| v1.2 | 云测平台支持（BrowserStack / Sauce Labs） |
| v1.3 | 数据驱动测试（Excel / CSV / DB） |
| v1.4 | 关键字驱动引擎 |
| v2.0 | 可视化测试管理平台 |

---

## 9. 风险与注意事项

- **iOS 仅 macOS 可执行**：框架设计支持双平台，但 iOS 用例需在 Mac 环境运行
- **定位器维护成本**：原生 App 建议使用 resource-id / accessibility id，避免脆弱 xpath
- **Appium 2 驱动分离**：Capabilities 使用 W3C 格式（Options 对象），弃用旧版 desired_capabilities 字典
- **并行执行注意**：每个 worker 需独立 device，避免 session 冲突

---

## 10. 验收标准

- [x] plan.md 与 README.md 内容完整、可直接指导开发
- [ ] `pytest tests/android/ --platform=android` 可启动 Driver 并执行示例用例
- [ ] `pytest tests/ios/ --platform=ios` 在 macOS + 模拟器环境可执行
- [ ] 失败自动截图并出现在 Allure 报告
- [ ] 新增 Page / Test 无需修改 core 层代码
