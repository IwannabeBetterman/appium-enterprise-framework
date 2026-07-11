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
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup Python') {
            steps {
                powershell '''
                python -m venv .venv
                .\\.venv\\Scripts\\pip install -U pip
                .\\.venv\\Scripts\\pip install -r requirements.txt
                '''
            }
        }

        stage('Check Device') {
            steps {
                powershell "./scripts/jenkins/check_device.ps1 -Device $env:DEVICE"
            }
        }

        stage('Start Appium') {
            steps {
                powershell './scripts/jenkins/start_appium.ps1 -Port $env:APPIUM_PORT'
            }
        }

        stage('Run Tests') {
            steps {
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

    post {
        always {
            powershell './scripts/jenkins/stop_appium.ps1 -Port $env:APPIUM_PORT'
            allure includeProperties: false, jdk: '', results: [[path: 'reports/allure-results']]
            archiveArtifacts artifacts: 'reports/allure-results/**, logs/*.log, appium-ci.log', allowEmptyArchive: true
        }
        success {
            echo 'Android UI tests passed.'
        }
        failure {
            echo 'Android UI tests failed. Check Allure report and archived logs.'
        }
    }
}
