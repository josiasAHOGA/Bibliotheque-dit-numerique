pipeline {
    agent any

    environment {
        COMPOSE_PROJECT_NAME = 'bibliotheque-numerique'
    }

    stages {

        stage('Récupération du code') {
            steps {
                echo '📥 Clonage du dépôt GitHub...'
                checkout scm
                echo "✅ Code récupéré — branche : ${env.BRANCH_NAME ?: 'main'}"
            }
        }

        stage('Vérification de l\'environnement') {
            steps {
                echo '🔍 Vérification des outils Docker...'
                sh 'docker --version'
                sh 'docker compose version'
                sh '''
                    for f in service-livres/Dockerfile service-utilisateurs/Dockerfile \
                              service-emprunts/Dockerfile frontend/Dockerfile docker-compose.yml Jenkinsfile; do
                        [ -f "$f" ] && echo "✅ $f" || (echo "❌ $f manquant" && exit 1)
                    done
                '''
            }
        }

        stage('Build des images Docker') {
            steps {
                echo '🏗️ Construction des images Docker...'
                sh 'docker compose build --no-cache'
                echo '✅ Images construites avec succès.'
            }
        }

        stage('Arrêt des conteneurs existants') {
            steps {
                echo '🛑 Arrêt des anciens conteneurs...'
                sh 'docker compose down --remove-orphans || true'
            }
        }

        stage('Déploiement') {
            steps {
                echo '🚀 Démarrage de tous les services...'
                sh 'docker compose up -d'
                echo '⏳ Attente du démarrage des services (20s)...'
                sh 'sleep 20'
            }
        }

        stage('Vérification de la santé') {
            steps {
                echo '🩺 Vérification des endpoints /health...'
                sh '''
                    check_health() {
                        URL=$1
                        NAME=$2
                        STATUS=$(curl -s -o /dev/null -w "%{http_code}" $URL/health 2>/dev/null || echo "000")
                        if [ "$STATUS" = "200" ]; then
                            echo "✅ $NAME est opérationnel (HTTP $STATUS)"
                        else
                            echo "❌ $NAME ne répond pas (HTTP $STATUS)"
                            exit 1
                        fi
                    }
                    check_health "http://localhost:8001" "Service Livres"
                    check_health "http://localhost:8002" "Service Utilisateurs"
                    check_health "http://localhost:8003" "Service Emprunts"
                    echo "✅ Tous les services sont opérationnels."
                '''
            }
        }
    }

    post {
        success {
            echo '''
╔══════════════════════════════════════════════════╗
║  ✅  DÉPLOIEMENT RÉUSSI                          ║
║  🌐  Frontend      : http://localhost:80         ║
║  📖  API Livres    : http://localhost:8001/docs  ║
║  👥  API Utilisateurs: http://localhost:8002/docs ║
║  🔄  API Emprunts  : http://localhost:8003/docs  ║
╚══════════════════════════════════════════════════╝
            '''
        }
        failure {
            echo '❌ Pipeline échoué. Affichage des logs...'
            sh 'docker compose logs --tail=30 || true'
        }
        always {
            echo '📋 Pipeline terminé — Bibliothèque Numérique DIT — Groupe 2'
        }
    }
}
