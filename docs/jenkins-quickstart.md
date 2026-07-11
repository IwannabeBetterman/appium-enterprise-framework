# Jenkins 快速上手（Windows，无需 Docker / Git）

本文档适用于：**本机 Windows + Android 模拟器 + 无 Git 仓库** 的场景。

---

## 一、安装 Jenkins

1. 打开 https://www.jenkins.io/download/ ，下载 **Windows** 安装包
2. 安装完成后访问：http://localhost:8080
3. 按向导完成初始化，安装 **推荐插件**
4. 进入 **Manage Jenkins → Plugins**，搜索并安装：
   - **Allure Jenkins Plugin**

---

## 二、配置本机节点标签

单机部署时，Jenkins Master 和 Agent 在同一台电脑：

1. **Manage Jenkins → Nodes**
2. 点击 **Built-In Node → Configure**
3. **Labels** 填入：

   ```
   windows-android
   ```

4. 保存

---

## 三、确认测试环境

在 PowerShell 中执行：

```powershell
python --version
node -v
appium -v
adb devices
```

应看到：

```
emulator-5554   device
```

本地先跑通 smoke（可选但推荐）：

```powershell
cd "D:\AI study projects\cursor_demo\demo1"
.\scripts\jenkins\check_device.ps1 -Device emulator-5554
.\scripts\jenkins\start_appium.ps1
.\scripts\jenkins\run_smoke.ps1 -Device emulator-5554
.\scripts\jenkins\stop_appium.ps1
```

---

## 四、创建 Pipeline Job（粘贴脚本）

1. Jenkins 首页 → **New Item**
2. 名称填：`appium-android-smoke`
3. 类型选：**Pipeline** → OK
4. 勾选 **This project is parameterized**（Pipeline 脚本里已定义参数时会自动出现）
5. 滚动到 **Pipeline** 区域：
   - Definition 选 **Pipeline script**
   - 将下方 **整段脚本** 粘贴到 Script 文本框
6. 点击 **Save**

---

## 五、Pipeline 脚本（复制粘贴）

> 来源：项目根目录 [`Jenkinsfile.local`](../Jenkinsfile.local)  
> 无 Git 版本，直接读取本机项目路径。

```groovy
pipeline {
    agent {
        label 'windows-android'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 60, unit: 'MINUTES')
    }

    parameters {
        string(
            name: 'PROJECT_DIR',
            defaultValue: 'D:\\AI study projects\\cursor_demo\\demo1',
            description: '项目在本机的绝对路径'
        )
        choice(name: 'PLATFORM', choices: ['android'], description: 'Target platform')
        choice(name: 'ENV', choices: ['dev', 'staging'], description: 'Environment')
        string(name: 'DEVICE', defaultValue: 'emulator-5554', description: 'Android device id')
        string(name: 'TEST_PATH', defaultValue: 'tests/android/test_home.py', description: 'Test path')
        booleanParam(name: 'RUN_SMOKE_ONLY', defaultValue: true, description: 'Run smoke tests only')
        string(name: 'RERUNS', defaultValue: '1', description: 'Number of reruns on failure')
    }

    environment {
        APPIUM_SERVER_URL = 'http://127.0.0.1:4723'
        APPIUM_PORT = '4723'
    }

    stages {
        stage('Setup Python') {
            steps {
                dir("${params.PROJECT_DIR}") {
                    powershell '''
                    python -m venv .venv
                    .\\.venv\\Scripts\\pip install -U pip
                    .\\.venv\\Scripts\\pip install -r requirements.txt
                    '''
                }
            }
        }

        stage('Check Device') {
            steps {
                dir("${params.PROJECT_DIR}") {
                    powershell "./scripts/jenkins/check_device.ps1 -Device $env:DEVICE"
                }
            }
        }

        stage('Start Appium') {
            steps {
                dir("${params.PROJECT_DIR}") {
                    powershell './scripts/jenkins/start_appium.ps1 -Port $env:APPIUM_PORT'
                }
            }
        }

        stage('Run Tests') {
            steps {
                dir("${params.PROJECT_DIR}") {
                    script {
                        def testArgs = params.RUN_SMOKE_ONLY
                            ? "tests/android/test_home.py -m smoke"
                            : params.TEST_PATH
                        powershell """
                        ./scripts/jenkins/run_smoke.ps1 `
                            -Platform ${params.PLATFORM} `
                            -Env ${params.ENV} `
                            -Device ${params.DEVICE} `
                            -TestPath '${testArgs}' `
                            -Reruns ${params.RERUNS}
                        """
                    }
                }
            }
        }
    }

    post {
        always {
            dir("${params.PROJECT_DIR}") {
                powershell './scripts/jenkins/stop_appium.ps1 -Port $env:APPIUM_PORT'
                allure includeProperties: false, jdk: '', results: [[path: 'reports/allure-results']]
                archiveArtifacts artifacts: 'reports/allure-results/**, logs/*.log, appium-ci.log', allowEmptyArchive: true
            }
        }
        success {
            echo 'Android UI tests passed.'
        }
        failure {
            echo 'Android UI tests failed. Check Allure report and archived logs.'
        }
    }
}
```

---

## 六、首次构建

1. 先启动 Android 模拟器
2. 打开 Job → **Build with Parameters**
3. 确认参数：
   - `PROJECT_DIR` = `D:\AI study projects\cursor_demo\demo1`（改成你的实际路径）
   - `DEVICE` = `emulator-5554`
   - `RUN_SMOKE_ONLY` = 勾选
4. 点击 **Build**
5. 构建完成后点击左侧 **Allure Report** 查看报告

---

## 七、Pipeline 阶段说明

| 阶段 | 作用 |
|------|------|
| Setup Python | 创建 venv 并安装 requirements.txt |
| Check Device | adb 检查模拟器是否在线 |
| Start Appium | 启动 Appium 并等待就绪 |
| Run Tests | 执行 `test_home.py` smoke 用例 |
| post always | 关闭 Appium、归档 Allure 结果 |

---

## 八、常见问题

### There are no nodes with the label 'windows-android'

→ 给 **Built-In Node** 添加标签 `windows-android`（见第二节）

### Device 'emulator-5554' not found

→ 先启动模拟器，执行 `adb devices` 确认在线

### Appium failed to start

→ 检查 4723 端口是否被占用，或手动执行 `.\scripts\jenkins\start_appium.ps1` 排查

### PROJECT_DIR 路径错误

→ Build with Parameters 里改成项目实际绝对路径，注意 Windows 反斜杠写法

---

## 九、后续接入 Git

项目上传到 Git 后，可改用 [`Jenkinsfile`](../Jenkinsfile)（含 `checkout scm`），Pipeline 定义改为 **Pipeline script from SCM**。
