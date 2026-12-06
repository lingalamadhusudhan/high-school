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
                            python -m venv venv
                            venv\\Scripts\\python.exe -m pip install --upgrade pip
                            venv\\Scripts\\python.exe -m pip install -r requirements.txt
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
                        bat 'venv\\Scripts\\python.exe -m pytest -v'
                    }
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    if (isUnix()) {
                        sh '''
                            export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
                            docker build -t %IMAGE_NAME%:%BUILD_NUMBER% -t %IMAGE_NAME%:latest .
                        '''.replace('%IMAGE_NAME%', env.IMAGE_NAME).replace('%BUILD_NUMBER%', env.BUILD_NUMBER)
                    } else {
                        bat "docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest ."
                    }
                }
            }
        }

        stage('Push Docker Image') {
            when { branch 'main' }
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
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
    }

    post {
        success { echo 'Pipeline succeeded' }
        failure { echo 'Pipeline failed' }
    }
}