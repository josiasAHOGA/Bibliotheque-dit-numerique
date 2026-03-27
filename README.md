# 📚 Bibliothèque Numérique DIT — Groupe 2

> Projet DevOps — Master 1 Intelligence Artificielle  
> Dakar Institute of Technology — Mars 2026  
> **Groupe 2 :** AHOGA Josias · BAH Mamoudou · BAMBA Yannick · DIOP Seynabou

---

## 🏗️ Architecture

Application microservices avec **3 services FastAPI indépendants** + **1 frontend Vue.js 3** + **3 bases PostgreSQL**.

```
frontend (Vue.js 3 + Nginx)  :80
    ├── service-livres  (FastAPI)   :8001  ← db-livres (PostgreSQL)
    ├── service-utilisateurs (FastAPI) :8002  ← db-utilisateurs (PostgreSQL)
    └── service-emprunts (FastAPI)  :8003  ← db-emprunts (PostgreSQL)
```

---

## 🚀 Lancement avec Docker Compose

```bash
# 1. Cloner le dépôt
git clone https://github.com/groupe2-dit/bibliotheque-numerique.git
cd bibliotheque-numerique

# 2. Lancer tous les services
docker compose up --build

# 3. Accéder à l'application
# Frontend :       http://localhost
# Docs Livres :    http://localhost:8001/docs
# Docs Utilisateurs: http://localhost:8002/docs
# Docs Emprunts :  http://localhost:8003/docs
```

---

## 📡 API REST

### Service Livres — port 8001

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/livres` | Lister tous les livres |
| GET | `/livres/recherche?q=...` | Rechercher par titre/auteur/ISBN |
| GET | `/livres/{id}` | Obtenir un livre |
| POST | `/livres` | Ajouter un livre |
| PUT | `/livres/{id}` | Modifier un livre |
| DELETE | `/livres/{id}` | Supprimer un livre |
| GET | `/health` | Santé du service |

### Service Utilisateurs — port 8002

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/utilisateurs` | Lister les membres |
| GET | `/utilisateurs/type/{type}` | Filtrer par type |
| GET | `/utilisateurs/{id}` | Profil d'un membre |
| POST | `/utilisateurs` | Inscrire un membre |
| PUT | `/utilisateurs/{id}` | Modifier un membre |
| DELETE | `/utilisateurs/{id}` | Supprimer un membre |
| GET | `/health` | Santé du service |

### Service Emprunts — port 8003

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/emprunts` | Historique complet |
| GET | `/emprunts/en-cours` | Emprunts actifs |
| GET | `/emprunts/retards` | Emprunts en retard |
| GET | `/emprunts/utilisateur/{id}` | Historique d'un membre |
| POST | `/emprunts` | Créer un emprunt |
| PUT | `/emprunts/{id}/retour` | Enregistrer le retour |
| GET | `/health` | Santé du service |

---

## 🔁 Pipeline Jenkins

1. Créer un projet **Pipeline** dans Jenkins
2. Choisir **Pipeline script from SCM** → Git
3. URL du dépôt GitHub + branche **main**
4. Script Path : **Jenkinsfile**
5. Lancer **Build Now**

**Étapes :** Récupération → Vérification → Build Docker → Arrêt → Déploiement → Healthcheck

---

## 📁 Structure du projet

```
bibliotheque-numerique/
├── service-livres/
│   ├── main.py · models.py · schemas.py · database.py
│   ├── requirements.txt · Dockerfile
├── service-utilisateurs/
│   ├── main.py · models.py · schemas.py · database.py
│   ├── requirements.txt · Dockerfile
├── service-emprunts/
│   ├── main.py · models.py · schemas.py · database.py
│   ├── requirements.txt · Dockerfile
├── frontend/
│   ├── src/views/ · src/services/ · src/router/
│   ├── nginx.conf · Dockerfile · vite.config.js
├── docker-compose.yml
├── Jenkinsfile
└── README.md
```

---

## 👥 Équipe — Groupe 2

| Nom | Prénom |
|-----|--------|
| AHOGA | Josias |
| BAH | Mamoudou |
| BAMBA | Yannick |
| DIOP | Seynabou |

Master 1 Intelligence Artificielle · DIT · Promotion 2025–2026
