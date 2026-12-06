pipeline {
    agent any

    environment {
        SECRET_KEY  = 'jenkins-test-secret-key'
        DEBUG       = 'True'
        DB_NAME     = 'test'
        DB_USER     = 'test'
        DB_PASSWORD = 'test'
        DB_HOST     = 'localhost'
        DB_PORT     = '5432'
        IMAGE_NAME  = 'madhu58/school-app'
        WIN_PYTHON  = 'C:\\Users\\MADHUSUDHANLINGALA\\AppData\\Local\\Programs\\Python\\Python312\\python.exe'
        KUBECONFIG  = 'C:\\ProgramData\\Jenkins\\.kube\\config'
    }

    stages {
        stage('Install Dependencies') {
            steps {
                script {
                    if (isUnix()) {
                        sh '''
                            export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
                            python3.12 -m venv venv
                            ./venv/bin/python -m pip install --upgrade pip
                            ./venv/bin/python -m pip install -r requirements.txt
                        '''
                    } else {
                        bat '''
                            "%WIN_PYTHON%" -m pip install --upgrade pip
                            "%WIN_PYTHON%" -m pip install -r requirements.txt
                        '''
                    }
                }
            }
        }

        stage('Test') {
            steps {
                script {
                    if (isUnix()) {
                        sh './venv/bin/python -m pytest -v'
                    } else {
                        bat '"%WIN_PYTHON%" -m pytest -v'
                    }
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    if (isUnix()) {
                        sh """
                            export PATH="/opt/homebrew/bin:/usr/local/bin:\$PATH"
                            docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest .
                        """
                    } else {
                        bat "docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest ."
                    }
                }
            }
        }

        stage('Push Docker Image') {
            when {
                anyOf {
                    branch 'main'
                    environment name: 'GIT_BRANCH', value: 'origin/main'
                    environment name: 'GIT_BRANCH', value: 'main'
                }
            }
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'docker-creds',
                    usernameVariable: 'DH_USER',
                    passwordVariable: 'DH_PASS'
                )]) {
                    script {
                        if (isUnix()) {
                            sh '''
                                export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
                                echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                                docker push ${IMAGE_NAME}:${BUILD_NUMBER}
                                docker push ${IMAGE_NAME}:latest
                            '''
                        } else {
                            bat '''
                                echo %DH_PASS% | docker login -u %DH_USER% --password-stdin
                                docker push %IMAGE_NAME%:%BUILD_NUMBER%
                                docker push %IMAGE_NAME%:latest
                            '''
                        }
                    }
                }
            }
        }

        stage('Deploy to Kubernetes') {
            when {
                anyOf {
                    branch 'main'
                    environment name: 'GIT_BRANCH', value: 'origin/main'
                    environment name: 'GIT_BRANCH', value: 'main'
                }
            }
            steps {
                script {
                    if (isUnix()) {
                        sh '''
                            export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
                            kubectl apply -f k8s/
                            kubectl rollout restart deployment/schoolapp-web
                            kubectl rollout status deployment/schoolapp-web --timeout=90s
                        '''
                    } else {
                        bat '''
                            kubectl --kubeconfig="%KUBECONFIG%" apply -f k8s\\
                            kubectl --kubeconfig="%KUBECONFIG%" rollout restart deployment/schoolapp-web
                            kubectl --kubeconfig="%KUBECONFIG%" rollout status deployment/schoolapp-web --timeout=90s
                        '''
                    }
                }
            }
        }
    }

    post {
        success { echo 'Pipeline succeeded' }
        failure { echo 'Pipeline failed' }
    }
}