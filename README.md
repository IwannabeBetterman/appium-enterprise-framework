# Appium Enterprise Framework

基于 Python + Appium 2.x 的企业级原生 App 自动化测试框架，支持 Android 与 iOS 双平台，采用 Page Object Model 分层架构。

## 特性

- **双平台支持**：Android（UiAutomator2）与 iOS（XCUITest）统一 API
- **Page Object Model**：页面逻辑与测试逻辑分离，易于维护
- **YAML 配置驱动**：Capabilities、定位器、环境配置外部化
- **Allure 报告**：步骤追踪、失败截图、环境信息
- **并行 & 重试**：pytest-xdist 并行执行，pytest-rerunfailures 失败重试
- **企业级日志**：loguru 结构化日志，按文件轮转

## 环境准备

### 通用

| 组件 | 版本 |
|------|------|
| Python | >= 3.10 |
| Node.js | >= 18 |
| Appium Server | 2.x |

```bash
# 安装 Appium 2
npm install -g appium

# 安装驱动
appium driver install uiautomator2
appium driver install xcuitest
```

### Android

- JDK 11+
- Android SDK + platform-tools（确保 `adb` 在 PATH 中）
- 启动模拟器或连接 USB 调试真机

```bash
adb devices   # 确认设备可见
```

### iOS（需 macOS）

- Xcode + Command Line Tools
- 模拟器或真机（需签名配置）
- WebDriverAgent 由 Appium 自动管理

## 快速开始

### 1. 克隆并安装依赖

```bash
cd demo1
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. 配置环境

```bash
cp .env.example .env
```

编辑 `.env` 和 `config/capabilities/` 下的 YAML 文件，填入你的 App 信息：

```yaml
# config/capabilities/android.yaml
platformName: Android
automationName: UiAutomator2
deviceName: emulator-5554
appPackage: com.example.app        # 改为你的包名
appActivity: .MainActivity          # 改为你的启动 Activity
noReset: true
```

### 3. 启动 Appium Server

```bash
appium
```

默认监听 `http://127.0.0.1:4723`。

### 4. 运行测试

```bash
# Android
pytest tests/android/ --platform=android --env=dev -v

# iOS（macOS）
pytest tests/ios/ --platform=ios --env=dev -v

# 指定设备
pytest tests/android/ --platform=android --device=emulator-5554 -v

# 并行执行（每个 worker 需独立设备）
pytest tests/android/ --platform=android -n 2 -v

# 失败重试
pytest tests/android/ --platform=android --reruns 2 -v
```

### 5. 查看 Allure 报告

```bash
# Windows (PowerShell)
allure serve reports/allure-results

# 或使用脚本
bash scripts/generate_allure_report.sh
```

## 配置说明

### 环境配置 — `config/environments.yaml`

```yaml
dev:
  appium_server_url: "http://127.0.0.1:4723"
  implicit_wait: 10
  explicit_wait: 30

staging:
  appium_server_url: "http://127.0.0.1:4723"
  implicit_wait: 15
  explicit_wait: 45
```

通过 `--env=dev` 或环境变量 `ENV=dev` 切换。

### Capabilities — `config/capabilities/`

按平台分别维护 `android.yaml` 和 `ios.yaml`，框架自动加载并构建 W3C Options。

### 定位器 — `config/locators/`

```yaml
# config/locators/login.yaml
username_input:
  android: { strategy: id, value: "com.example:id/username" }
  ios:     { strategy: accessibility_id, value: "usernameField" }
```

支持的 strategy：`id`、`accessibility_id`、`xpath`、`class_name`、`android_uiautomator`、`ios_predicate`。

## 编写用例指南

### 新增 Page Object

1. 在 `config/locators/` 添加定位器 YAML
2. 在 `pages/android/` 或 `pages/ios/` 创建 Page 类，继承 `BasePage`
3. 实现业务方法（如 `login()`、`logout()`）

```python
# pages/android/login_page.py
from pages.base_page import BasePage

class LoginPage(BasePage):
    LOCATOR_FILE = "login"

    def login(self, username: str, password: str) -> None:
        self.input_text("username_input", username)
        self.input_text("password_input", password)
        self.click("login_button")
```

### 新增测试用例

1. 在 `tests/conftest.py` 添加 page fixture（如需要）
2. 在 `tests/android/` 或 `tests/ios/` 编写测试

```python
import allure
import pytest

@allure.feature("Login")
@pytest.mark.android
@pytest.mark.smoke
class TestLogin:
    def test_login_success(self, login_page):
        login_page.login("user@example.com", "password123")
        assert login_page.is_displayed("welcome_message")
```

## 目录结构

```
demo1/
├── config/          # 配置文件（环境、Capabilities、定位器）
├── core/            # 核心引擎（Driver、Config、Logger、Platform）
├── pages/           # Page Object 层
├── components/      # 可复用 UI 组件
├── utils/           # 工具类（等待、手势、截图、定位器解析）
├── tests/           # 测试用例
├── scripts/         # 辅助脚本
│   ├── jenkins/     # Jenkins CI 脚本（Windows Agent）
│   └── docker/      # Docker 容器脚本
├── docker/          # Docker 构建与入口脚本
├── Dockerfile       # 测试运行器镜像
├── docker-compose.yml
├── Jenkinsfile      # Windows Agent 版 Pipeline
├── Jenkinsfile.docker  # Docker 版 Pipeline
├── reports/         # Allure 结果（gitignore）
└── logs/            # 运行日志（gitignore）
```

## CLI 参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--platform` | android | 目标平台：android / ios |
| `--env` | dev | 运行环境：dev / staging |
| `--device` | - | 覆盖 deviceName |
| `--reruns` | 0 | 失败重试次数 |
| `-n` | 1 | 并行 worker 数 |

## Jenkins CI/CD（推荐，无需 Docker）

> **本地没有 Docker 时，请使用本节方案。**  
> Master 和 Agent 可以先在同一台 Windows 电脑上运行。

### 架构说明

```
Jenkins Master（调度）  →  Windows Agent（执行）
                              ├── Python + pytest
                              ├── Appium Server（流水线内按需启动）
                              ├── Android 模拟器 / 真机
                              └── Allure 报告
```

- **Jenkins Master**：管理任务、展示报告（可和 Agent 在同一台 Windows 上）
- **Windows Agent**：真正执行测试的机器，标签需设为 `windows-android`

### 第一次安装 Jenkins（Windows）

1. 下载安装包：https://www.jenkins.io/download/  
   选 **Windows** 版本，按向导安装（会安装为 Windows 服务）
2. 安装完成后浏览器访问：http://localhost:8080
3. 按提示完成初始化，安装推荐插件
4. 额外安装插件：**Allure Jenkins Plugin**
5. 给本机节点打标签（单机部署必做）：
   - **Manage Jenkins → Nodes → Built-In Node → Configure**
   - **Labels** 填入：`windows-android`
   - 保存

### Agent 节点前置条件

在 Windows Agent 上安装并验证：

```powershell
python --version    # >= 3.10
node -v             # >= 18
appium -v
adb devices         # 能看到 emulator-5554
```

### Jenkins 必装插件

- Pipeline
- Git
- Allure Jenkins Plugin

### 创建 Jenkins Job

**方式 A：Pipeline 直接粘贴（无 Git 时推荐）**

详细步骤见 **[docs/jenkins-quickstart.md](docs/jenkins-quickstart.md)**（含完整可复制 Pipeline 脚本）。

1. **New Item → Pipeline**，名称：`appium-android-smoke`
2. Pipeline 定义选 **Pipeline script**
3. 将 [`Jenkinsfile.local`](Jenkinsfile.local) 的内容粘贴进去
4. 保存 → **Build with Parameters** 运行（确认 `PROJECT_DIR` 路径正确）

**方式 B：从 Git 仓库拉取**

1. **New Item → Pipeline**
2. Pipeline script from SCM → Git → Script Path: `Jenkinsfile`
3. **Build with Parameters** 首次运行

### Pipeline 参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| PLATFORM | android | 目标平台 |
| ENV | dev | 运行环境 |
| DEVICE | emulator-5554 | 设备 ID |
| RUN_SMOKE_ONLY | true | 仅跑 smoke 用例 |
| TEST_PATH | tests/android/test_home.py | 全量时指定路径 |
| RERUNS | 1 | 失败重试次数 |

### 本地模拟 Jenkins 步骤

不启动 Jenkins 也可在本地验证 CI 脚本：

```powershell
# 1. 确认设备
.\scripts\jenkins\check_device.ps1 -Device emulator-5554

# 2. 启动 Appium
.\scripts\jenkins\start_appium.ps1

# 3. 跑 smoke
.\scripts\jenkins\run_smoke.ps1 -Device emulator-5554

# 4. 停止 Appium
.\scripts\jenkins\stop_appium.ps1
```

### 注意事项

- 一台 Agent 一台设备时，Pipeline 已设置 `disableConcurrentBuilds`，避免抢设备
- 首次建议只跑 `test_home.py` smoke，通过后再扩展全量
- iOS 需单独 macOS Agent，不能和 Android 共用一个 Windows 节点

## Docker 容器化部署（可选，需安装 Docker Desktop）

> 本地未安装 Docker 可跳过本节，使用上方 Jenkins 方案即可。

通过 Docker 运行 **Jenkins + Appium + 测试容器**，Appium 容器通过 `host.docker.internal:5554` 连接宿主机上的 Android 模拟器。

### 架构

```
宿主机 Windows
├── Android 模拟器 (emulator-5554)  ← 需提前启动
└── Docker Desktop
    ├── jenkins    → http://localhost:8080
    ├── appium     → http://localhost:4723
    └── test-runner → pytest 执行环境
```

### 前置条件

- 安装 [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- 宿主机先启动 Android 模拟器，并确认：

```powershell
adb devices
# 应看到 emulator-5554   device
```

### 快速开始

```powershell
cd "d:\AI study projects\cursor_demo\demo1"

# 1. 启动 Jenkins + Appium 容器
.\scripts\docker\start_stack.ps1

# 2. 跑 smoke 测试（在 test-runner 容器内执行 pytest）
.\scripts\docker\run_smoke.ps1

# 3. 查看 Allure（在宿主机）
allure serve reports/allure-results
```

### 常用命令

```powershell
# 仅启动 Appium
docker compose up -d appium

# 手动跑测试
docker compose run --rm test-runner pytest tests/android/test_home.py `
  --platform=android --env=docker --device=host.docker.internal:5554 -m smoke -v

# 查看 Appium 日志
docker compose logs -f appium

# 停止所有容器
docker compose down
```

### Docker 与本地配置差异

| 项 | 本地 | Docker |
|----|------|--------|
| Appium 地址 | `http://127.0.0.1:4723` | `http://appium:4723` |
| 环境 | `--env=dev` | `--env=docker` |
| 设备 ID | `emulator-5554` | `host.docker.internal:5554` |

Docker 环境配置见 `config/environments.yaml` 中的 `docker` 段。

### Jenkins + Docker Pipeline

1. 执行 `.\scripts\docker\start_stack.ps1` 启动 Jenkins
2. 浏览器打开 http://localhost:8080 ，完成初始化
3. 安装插件：Pipeline、Git、Allure
4. 创建 Pipeline Job，Script Path 填 **`Jenkinsfile.docker`**
5. Jenkins 容器已挂载 Docker Socket，可在 Pipeline 内执行 `docker compose`

获取 Jenkins 初始密码：

```powershell
docker exec appium-jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

### Docker 文件说明

| 文件 | 说明 |
|------|------|
| `docker-compose.yml` | Jenkins / Appium / test-runner 编排 |
| `Dockerfile` | 测试运行器镜像（Python + pytest） |
| `docker/jenkins/Dockerfile` | 带 Docker CLI 的 Jenkins 镜像 |
| `docker/appium-entrypoint.sh` | 启动 Appium 并 adb connect 宿主机设备 |
| `Jenkinsfile.docker` | Docker 版 CI Pipeline |

## 常见问题

### session not created

- 确认 Appium Server 已启动：`appium`
- 确认设备在线：`adb devices`（Android）或 `xcrun simctl list`（iOS）
- 检查 capabilities 中 appPackage/bundleId 是否正确

### WDA timeout（iOS）

- 首次运行 WDA 编译较慢，增大 `config/environments.yaml` 中的 `explicit_wait`
- 确认 Xcode 版本与 iOS 版本兼容
- 真机需正确配置签名

### 定位器找不到元素

- 使用 Appium Inspector 或 `adb shell uiautomator dump` 确认定位器
- 优先使用 resource-id（Android）/ accessibility id（iOS）
- 检查是否需要等待页面加载完成

### 并行执行 session 冲突

- 每个 worker 必须绑定不同设备
- 使用 `--device` 或在 capabilities 中配置不同 deviceName

### Docker 容器连不上模拟器

- 确认宿主机模拟器已启动：`adb devices`
- Docker 模式下设备 ID 用 `host.docker.internal:5554`，不是 `emulator-5554`
- 查看 Appium 容器日志：`docker compose logs appium`
- 确认 Docker Desktop 已启用 `host.docker.internal`（Docker Desktop 默认支持）

## License

MIT
