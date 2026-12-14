// Jenkins pipeline for a Windows agent (Jenkins installed natively on the dev PC).
// Runs the backend unit tests, then the API and Selenium tests against a separate
// "shop-ci" copy of the Docker stack. The steps are in ci/ci.ps1.
// Setup is in README.md, under "CI with Jenkins".
pipeline {
    agent any

    options {
        timeout(time: 30, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    environment {
        COMPOSE_PROJECT_NAME = 'shop-ci'   // never the dev project, so its data is safe
        SHOP_UI_HEADLESS = '1'
    }

    stages {
        stage('Unit tests') {
            steps {
                powershell '& ./ci/ci.ps1 -Step unit; exit $LASTEXITCODE'
            }
        }

        stage('Check ports') {
            steps {
                powershell '& ./ci/ci.ps1 -Step check-ports; exit $LASTEXITCODE'
            }
        }

        stage('Start stack') {
            steps {
                // The TLS-intercepting root CA (Norton) for the Docker builds; certs/*.crt is gitignored.
                withCredentials([file(credentialsId: 'extra-ca-cert', variable: 'EXTRA_CA')]) {
                    powershell 'Copy-Item -Force $env:EXTRA_CA certs/extra-ca.crt'
                }
                powershell '& ./ci/ci.ps1 -Step up; exit $LASTEXITCODE'
            }
        }

        stage('API + UI tests') {
            steps {
                powershell '& ./ci/ci.ps1 -Step stack-tests; exit $LASTEXITCODE'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/*.xml'
        }
        failure {
            powershell '& ./ci/ci.ps1 -Step logs'
            archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/compose.log'
        }
        cleanup {
            powershell '& ./ci/ci.ps1 -Step down'
            powershell 'Remove-Item -Force -ErrorAction SilentlyContinue certs/extra-ca.crt'
        }
    }
}
