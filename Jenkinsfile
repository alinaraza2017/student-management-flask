pipeline {
    agent any
    options { skipDefaultCheckout(); disableConcurrentBuilds() }
    triggers { githubPush() }
    environment {
        DB_PASSWORD = credentials('student-management-flask-db')
        DB_ROOT_PASSWORD = credentials('student-management-flask-root')
        COMPOSE_PROJECT_NAME = 'student-management-flask'
        EMAIL_TO = 'callmealinza@gmail.com'
    }
    stages {
        stage('Code Linting') {
            steps {
                deleteDir()
                checkout scm
                sh '''#!/bin/bash
set -o pipefail
docker run --rm -v "$PWD:/src" -w /src python:3.12-slim sh -c "pip install -q flake8==7.1.2 && flake8 app.py tests/test_app.py --max-line-length=99" 2>&1 | tee lint.log
'''
            }
        }
        stage('Code Build') {
            steps {
                sh 'docker run --rm -e PYTHONPYCACHEPREFIX=/tmp/pyc -v "$PWD:/src" -w /src python:3.12-slim sh -c "pip install -r requirements.txt && python -m py_compile app.py"'
            }
        }
        stage('Containerized Deployment') {
            steps {
                sh 'docker build -t student-management-flask:local .'
                sh 'docker compose up -d --force-recreate'
                sh 'docker compose ps'
                sh 'curl --fail --retry 30 --retry-delay 2 --retry-all-errors http://localhost:5000/'
            }
        }
        stage('Containerized Selenium Testing') {
            steps {
                sh 'mkdir -p reports'
                sh 'docker build -t student-management-flask-tests:local tests'
                sh 'docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp --network student-management-flask_default -e APP_URL=http://app:5000 -v "$PWD/reports:/reports" student-management-flask-tests:local'
            }
        }
    }
    post {
        always {
            script {
                if (!fileExists('reports/report.xml')) {
                    sh 'mkdir -p reports'
                    writeFile file: 'reports/report.xml', text: '<testsuite name="pipeline" tests="1" failures="0" errors="1"><testcase name="selenium-not-executed"><error message="No Selenium report produced; inspect pipeline console"/></testcase></testsuite>'
                }
            }
            junit testResults: 'reports/report.xml', skipMarkingBuildUnstable: true
            archiveArtifacts artifacts: 'reports/report.xml,lint.log', allowEmptyArchive: true
            emailext to: env.EMAIL_TO,
                subject: "Build #${env.BUILD_NUMBER} - ${currentBuild.currentResult}",
                body: "Build #${env.BUILD_NUMBER}\nStatus: ${currentBuild.currentResult}\nURL: ${env.BUILD_URL}",
                attachmentsPattern: 'reports/report.xml'
        }
    }
}
