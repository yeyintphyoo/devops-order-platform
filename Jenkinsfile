pipeline {
    agent {
        label 'python-docker'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 20, unit: 'MINUTES')
    }

    environment {
        PYTHONDONTWRITEBYTECODE = '1'
        PYTHONUNBUFFERED = '1'
        PIP_DISABLE_PIP_VERSION_CHECK = '1'
    }

    stages {
        stage('Checkout Source') {
            steps {
                checkout scm
            }
        }

        stage('Prepare Python Environment') {
            steps {
                sh '''
                    python3.12 --version

                    python3.12 -m venv --clear .venv

                    .venv/bin/python -m pip --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    .venv/bin/python -m pip install \
                        -r requirements-dev.lock
                '''
            }
        }

        stage('Dependency Validation') {
            steps {
                sh '''
                    .venv/bin/python -m pip check
                '''
            }
        }

        stage('Code Quality') {
            steps {
                sh '''
                    .venv/bin/ruff check backend/

                    .venv/bin/ruff format --check backend/
                '''
            }
        }

        stage('Unit Tests and Coverage') {
            steps {
                sh '''
                    .venv/bin/python -m pytest -v \
                        -p no:cacheprovider \
                        --cov=backend/app \
                        --cov-report=term-missing \
                        --cov-fail-under=95 \
                        backend/tests/
                '''
            }
        }
    }

    post {
        success {
            echo 'All application quality gates passed.'
        }

        failure {
            echo 'Pipeline failed. Review the console output.'
        }

        always {
            echo "Build result: ${currentBuild.currentResult}"
        }
    }
}
