// Pipeline declarativo CI/CD — Proyecto Parcial Grupo D
// Etapas: Checkout -> Build -> Test -> Deploy
// Se ejecuta dentro del contenedor de Jenkins definido en /jenkins (incluye Python 3 y Docker CLI).
pipeline {
    agent any

    environment {
        IMAGE_NAME     = 'calculadora-grupo-d'
        CONTAINER_NAME = 'calculadora-grupo-d'
        APP_PORT       = '5000'
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build') {
            steps {
                // Entorno virtual aislado para no contaminar el Python del agente.
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    . .venv/bin/activate
                    mkdir -p reports
                    python -m pytest tests -v --junitxml=reports/junit.xml
                '''
            }
            post {
                always {
                    // Publica los resultados de las pruebas en la interfaz de Jenkins.
                    junit 'reports/junit.xml'
                }
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest .
                    docker rm -f ${CONTAINER_NAME} || true
                    docker run -d --name ${CONTAINER_NAME} \
                        -p ${APP_PORT}:5000 \
                        -e APP_VERSION=1.0.${BUILD_NUMBER} \
                        ${IMAGE_NAME}:${BUILD_NUMBER}
                '''
            }
        }
    }

    post {
        success {
            echo "Pipeline exitoso: aplicación desplegada en http://localhost:${APP_PORT}"
        }
        failure {
            echo 'El pipeline falló. Revisar la consola de la ejecución.'
        }
    }
}
