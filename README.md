# Site e-commerce — architecture microservices

Ce projet a été créé sur GitLab et encadré par l'un de nos professeurs. Nous n'avons plus accès à ce dépôt GitLab ; voici une copie disponible sur GitHub.

Ce projet est une application e-commerce composée de plusieurs API FastAPI déployées avec Docker Compose. Une passerelle centralise les appels HTTP, vérifie les jetons JWT et les transmet aux microservices concernés.

## Architecture

| Service | Rôle | Port hôte | Port conteneur |
|---|---|---:|---:|
| Gateway | Point d'entrée unique, routage HTTP et vérification JWT | `3000` | `8000` |
| Utilisateurs | Inscription, connexion, profil, mots de passe | `8001` | `8000` |
| Catalogue | Articles, catégories, filtres, recherche et images | `8002` | `8000` |
| Commandes | Création et consultation des commandes | `8003` | `8000` |
| Paiement | Paiement manuel simulé puis traitement via Stripe | `8004` | `8000` |
| Panier | Ajout, modification et validation du panier | `8005` | `8000` |
| PostgreSQL | Stockage partagé des données | `5432` | `5432` |

Infrastructure Docker :

```text
Client
  |
  | http://localhost:3000
  v
Gateway FastAPI
  |
  +-- /users      --> Utilisateurs
  +-- /articles   --> Catalogue
  +-- /home-content -> Catalogue
  +-- /panier     --> Panier
  +-- /orders     --> Commandes
  +-- /paiement   --> Paiement
```

PostgreSQL contient notamment `db_utilisateurs`, `db_catalogue` et `db_commande`. Les services Panier et Commandes utilisent actuellement leurs propres bases SQLite locales (`panier.db` et `commandes.db`).

## Prérequis

- Docker Desktop
- Docker Compose
- Un client HTTP comme Postman, Insomnia ou `curl`
- Une clé Stripe de test pour utiliser réellement le service de paiement

## Démarrage

Depuis le dossier `site-ecommerce` :

```powershell
docker compose up -d --build
```

Vérifier l'état des conteneurs :

```powershell
docker compose ps
```

Arrêter les services :

```powershell
docker compose down
```

Pour supprimer aussi le volume PostgreSQL et repartir d'une base initialisée à neuf :

```powershell
docker compose down -v
docker compose up -d --build
```

La première initialisation PostgreSQL exécute automatiquement [init-db.sql](./init-db.sql) et charge les données du catalogue.

## URLs principales

| Ressource | URL |
|---|---|
| API Gateway | http://localhost:3000 |
| Healthcheck gateway | http://localhost:3000/health |
| Documentation utilisateurs | http://localhost:8001/docs |
| Documentation catalogue | http://localhost:8002/docs |
| Documentation commandes | http://localhost:8003/docs |
| Documentation paiement | http://localhost:8004/docs |
| Documentation panier | http://localhost:8005/docs |

Toutes les applications doivent normalement être appelées via la gateway sur le port `3000`.

## Authentification JWT

Les routes publiques comprennent l'inscription, l'envoi des codes, la connexion, le catalogue et le rafraîchissement des tokens.

Pour les routes protégées, envoyer dans l'en-tête HTTP :

```text
Authorization: Bearer <access_token>
```

Dans Postman :

1. Connectez-vous avec `POST /users/connection`.
2. Copiez `access_token` ou `token` retourné par le service.
3. Activez l'onglet **Authorization** puis choisissez **Bearer Token**.
4. Collez uniquement le token, sans ajouter `Bearer` à nouveau.

Le secret JWT partagé est fourni par la configuration Docker. Sa valeur ne doit pas être publiée dans ce README ni dans les dépôts publics.

## Routes principales

### Utilisateurs

| Méthode | Route | Accès | Description |
|---|---|---|---|
| `POST` | `/users/register/envoyer_code` | Public | Demande un code d'inscription |
| `POST` | `/users/activer` | Public | Active un compte |
| `POST` | `/users/connection` | Public | Retourne les jetons JWT |
| `POST` | `/users/refresh_token` | Public | Rafraîchit le jeton d'accès |
| `POST` | `/users/logout` | Public | Invalide le refresh token |
| `PUT` | `/users/profile` | JWT | Modifie le prénom et/ou le nom |
| `POST` | `/users/envoyer_code_changement_mdp` | Public | Demande un code de réinitialisation |
| `PUT` | `/users/modifier_mdp` | Public | Change le mot de passe |

Exemple d'inscription :

```json
POST /users/register/envoyer_code
{
  "email": "utilisateur@example.com"
}
```

Puis activation :

```json
POST /users/activer
{
  "email": "utilisateur@example.com",
  "nom": "Dupont",
  "prenom": "Jean",
  "mot_de_passe": "<MOT_DE_PASSE>",
  "code": "<CODE_INSCRIPTION>"
}
```

Le code d'inscription est affiché dans les logs du conteneur `micro-service-utilisateurs` :

```powershell
docker compose logs -f utilisateurs
```

### Catalogue

| Méthode | Route | Accès | Description |
|---|---|---|---|
| `GET` | `/health` | Public | Vérifie le service catalogue |
| `GET` | `/home-content` | Public | Liste les articles mis en avant |
| `GET` | `/articles` | Public | Liste paginée des articles |
| `GET` | `/articles/{id}` | Public | Retourne le détail d'un article |
| `POST` | `/articles` | JWT | Crée un article |

Exemples :

```text
GET /articles?page=1&limit=10
GET /articles?category=Électronique&page=1&limit=10
GET /articles?sort=price&order=asc
GET /articles?sort=name&order=asc
GET /articles/1
```

Les paramètres disponibles pour `/articles` sont `category`, `page`, `limit`, `sort` et `order`. Les tris acceptés sont `name` et `price` ; les ordres acceptés sont `asc` et `desc`.

### Panier

| Méthode | Route | Accès | Description |
|---|---|---|---|
| `GET` | `/panier?id_user={id}` | JWT | Consulte un panier |
| `POST` | `/panier/item?id_user={id}&id_article={id}&nombre={qte}` | JWT | Ajoute ou augmente un article |
| `PUT` | `/panier/item?id_user={id}&id_article={id}&nombre={qte}` | JWT | Modifie une quantité |
| `DELETE` | `/panier/item?id_user={id}&id_article={id}` | JWT | Supprime un article |
| `DELETE` | `/panier?id_user={id}` | JWT | Vide le panier |
| `POST` | `/panier/valider?id_user={id}` | JWT | Convertit le panier en commande |

Exemple :

```text
POST /panier/item?id_user=1&id_article=1&nombre=2
```

### Commandes

| Méthode | Route | Accès | Description |
|---|---|---|---|
| `GET` | `/orders?id_user={id}` | JWT | Liste les commandes d'un utilisateur |
| `GET` | `/orders/{order_id}` | JWT | Retourne une commande |
| `POST` | `/orders?id_user={id}` | JWT | Crée une commande avec une liste d'articles |

Corps d'une création manuelle :

```json
[
  {
    "id": 2,
    "prix": 410.00,
    "nombre": 1
  }
]
```

### Paiement

| Méthode | Route | Accès | Description |
|---|---|---|---|
| `POST` | `/paiement/checkout/{order_id}` | JWT | Lance un paiement simulé |

Corps attendu :

```json
{
  "order_id": 1,
  "card_number": "<NUMERO_CARTE_DE_TEST>",
  "expiry_date": "<MM/AA>",
  "cvv": "<CVV>",
  "nom_facturation": "Jean Dupont",
  "adresse_facturation": "1 rue Exemple"
}
```

Les informations bancaires sont masquées. Utiliser uniquement les données de test prévues par le service. Une vraie clé Stripe est nécessaire pour la phase de création du PaymentIntent.

## Parcours de démonstration

1. Envoyer le code d'inscription :

```text
POST http://localhost:3000/users/register/envoyer_code
```

2. Lire le code dans les logs du conteneur utilisateurs, puis activer le compte.
3. Se connecter pour récupérer le jeton JWT.
4. Parcourir le catalogue :

```text
GET http://localhost:3000/home-content
GET http://localhost:3000/articles?page=1&limit=10
```

5. Ajouter des articles au panier :

```text
POST http://localhost:3000/panier/item?id_user=1&id_article=1&nombre=2
GET  http://localhost:3000/panier?id_user=1
```

6. Valider le panier :

```text
POST http://localhost:3000/panier/valider?id_user=1
```

7. Récupérer les commandes :

```text
GET http://localhost:3000/orders?id_user=1
```

8. Payer une commande :

```text
POST http://localhost:3000/paiement/checkout/1
```

## Configuration

Variables principales définies dans [docker-compose.yml](./docker-compose.yml) :

| Variable | Valeur par défaut Docker Compose |
|---|---|
| `POSTGRES_USER` | `admin` |
| `POSTGRES_PASSWORD` | Masqué — voir `docker-compose.yml` |
| `DATABASE_URL` | URL PostgreSQL du service utilisateur/commande/panier |
| `JWT_SECRET` | Masqué — secret partagé entre les services |
| `JWT_EXPIRE_HOURS` | `24` |
| `RJWT_EXPIRE_HOURS` | `168` |

Avant une mise en production :

- changer les mots de passe PostgreSQL ;
- remplacer les secrets JWT ;
- déplacer les clés Stripe hors du code source ;
- utiliser des variables d'environnement ou un gestionnaire de secrets ;
- supprimer les cartes de démonstration ou les limites derrière un environnement de test ;
- activer HTTPS ;
- configurer les volumes et sauvegardes PostgreSQL ;
- remplacer les bases SQLite des commandes et du panier si nécessaire.

## Développement local

Pour reconstruire un seul service :

```powershell
docker compose up -d --build utilisateurs
docker compose up -d --build catalogue
docker compose up -d --build gateway
```

Pour suivre les logs :

```powershell
docker compose logs -f gateway
docker compose logs -f utilisateurs
docker compose logs -f catalogue
docker compose logs -f panier
docker compose logs -f commande
docker compose logs -f paiement
```

Pour ouvrir PostgreSQL :

```powershell
docker exec -it ecommerce_postgres psql -U admin -d db_catalogue
```

## Dépannage

**Un service reste en état `exited`**

```powershell
docker compose logs --tail=100 <nom_du_service>
```

**La base ne contient pas les articles**

La commande `init-db.sql` ne s'exécute que lors de la création initiale du volume PostgreSQL :

```powershell
docker compose down -v
docker compose up -d --build
```

**Erreur `401` ou `403`**

- vérifier que le header commence exactement par `Bearer `;
- vérifier que le token n'est pas expiré ;
- vérifier que `JWT_SECRET` est identique dans tous les services ;
- utiliser un refresh token pour `/users/refresh_token` si nécessaire.

**Erreur `502` depuis la gateway**

Le microservice demandé est probablement arrêté ou son nom Docker Compose est inaccessible. Vérifier :

```powershell
docker compose ps
docker compose logs gateway
```

**Erreur de paiement Stripe**

Vérifier la clé Stripe utilisée par le service Paiement, sa validité dans l'environnement de test et les logs du conteneur `micro-service-paiement`.