pipeline {
    agent {
        label 'python-docker'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        buildDiscarder(logRotator(
            numToKeepStr: '10',
            artifactDaysToKeepStr: '30'
        ))
        timeout(time: 30, unit: 'MINUTES')
    }

    environment {
        PYTHONDONTWRITEBYTECODE = '1'
        PYTHONUNBUFFERED = '1'
        PIP_DISABLE_PIP_VERSION_CHECK = '1'

        BUILDKIT_HOST = 'tcp://buildkit:1234'
        IMAGE_NAME = 'devops-order-platform-backend'
        IMAGE_ARCHIVE = 'backend-image.tar'

        TRIVY_CACHE_DIR = '/home/jenkins/agent/.cache/trivy'

        GHCR_REGISTRY = 'ghcr.io'
        GHCR_IMAGE = 'ghcr.io/yeyintphyoo/devops-order-platform'
    }

    stages {
        stage('Checkout Source') {
            steps {
                checkout scm

                script {
                    env.IMAGE_TAG = sh(
                        script: 'git rev-parse --short=12 HEAD',
                        returnStdout: true
                    ).trim()
                }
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

        stage('Build Container Image') {
            steps {
                sh '''
                    buildctl --version

                    buildctl debug workers

                    rm -f "$IMAGE_ARCHIVE"
                    rm -rf security-reports

                    buildctl build \
                        --frontend dockerfile.v0 \
                        --local context=backend \
                        --local dockerfile=backend \
                        --opt filename=Dockerfile \
                        --opt platform=linux/amd64 \
                        --output "type=docker,name=${IMAGE_NAME}:${IMAGE_TAG},dest=${IMAGE_ARCHIVE}" \
                        --progress plain

                    ls -lh "$IMAGE_ARCHIVE"
                '''
            }
        }

        stage('Generate Vulnerability Report') {
            steps {
                sh '''
                    mkdir -p security-reports
                    mkdir -p "$TRIVY_CACHE_DIR"

                    trivy --version

                    trivy image \
                        --input "$IMAGE_ARCHIVE" \
                        --scanners vuln \
                        --severity CRITICAL,HIGH,MEDIUM,LOW \
                        --format json \
                        --output security-reports/backend-trivy-report.json \
                        --exit-code 0 \
                        --no-progress

                    ls -lh security-reports/
                '''
            }

            post {
                always {
                    archiveArtifacts(
                        artifacts: 'security-reports/*.json',
                        allowEmptyArchive: true,
                        fingerprint: true
                    )
                }
            }
        }

        stage('Container Security Gate') {
            steps {
                sh '''
                    trivy image \
                        --input "$IMAGE_ARCHIVE" \
                        --scanners vuln \
                        --severity CRITICAL \
                        --exit-code 1 \
                        --no-progress
                '''
            }
        }

        stage('Publish Container Image to GHCR') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'ghcr-credentials',
                        usernameVariable: 'GHCR_USERNAME',
                        passwordVariable: 'GHCR_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x
                        set -eu
                        umask 077

                        AUTH_DIR="$(mktemp -d)"
                        AUTH_FILE="${AUTH_DIR}/auth.json"

                        trap 'rm -rf "$AUTH_DIR"' EXIT

                        TARGET_IMAGE="${GHCR_IMAGE}:jenkins-${IMAGE_TAG}"

                        echo "===== Authenticate to GHCR ====="

                        printf '%s' "$GHCR_TOKEN" | skopeo login \
                            --authfile "$AUTH_FILE" \
                            --username "$GHCR_USERNAME" \
                            --password-stdin \
                            "$GHCR_REGISTRY"

                        unset GHCR_TOKEN

                        echo "===== Publish Container Image ====="

                        skopeo copy \
                            --authfile "$AUTH_FILE" \
                            "docker-archive:${IMAGE_ARCHIVE}" \
                            "docker://${TARGET_IMAGE}"

                        echo "===== Verify Published Image ====="

                        IMAGE_DIGEST="$(skopeo inspect \
                            --authfile "$AUTH_FILE" \
                            --format '{{.Digest}}' \
                            "docker://${TARGET_IMAGE}")"

                        test -n "$IMAGE_DIGEST"

                        echo "Published image: ${TARGET_IMAGE}"
                        echo "Published digest: ${IMAGE_DIGEST}"

                        echo "===== GHCR Publishing Completed ====="
                    '''
                }
            }
        }

    }

    post {

        success {
            echo 'All application and container security quality gates passed.'
            echo 'Container image successfully published and verified in GHCR.'
        }

        failure {
            echo 'Pipeline failed. Review the console output and security reports.'
        }

        always {
            echo "Build result: ${currentBuild.currentResult}"
        }

        cleanup {
            sh '''
                rm -f "$IMAGE_ARCHIVE"
                rm -rf security-reports
            '''
        }
    }
}
