# API Authentification Utilisateur

<<<<<<< HEAD
# Microservice Catalogue

## But
Créer un serveur Node.js avec Express pour fournir une API REST qui retourne des données en JSON.

## Installation

npm init -y  
npm install express  

## Lancement

node app.js  

## Test

http://localhost:3000/articles/1  

## Résultat attendu

{
  "id": "1",
  "name": "Produit exemple",
  "price": 20,
  "description": "Description du produit"
}

## Fonctionnement

Route utilisée :  
GET /articles/:id  

Permet de récupérer un article selon son identifiant.

## Git

git add .  
git commit -m "Ajout microservice node express"  
git pull --rebase  
git push  

## .gitignore

node_modules/  

## Conclusion

Ce projet permet de comprendre :
- Node.js
- Express
- API REST
- utilisation de Git
=======
API REST FastAPI pour la gestion des utilisateurs : inscription, connexion, modification de profil et réinitialisation de mot de passe.

---

## Prérequis

- Python 3.9+
- Dépendances : `fastapi`, `sqlalchemy`, `bcrypt`, `pyjwt`, `psycopg2-binary`

```bash
pip install fastapi uvicorn sqlalchemy bcrypt pyjwt psycopg2-binary
```

Démarrage :

```bash
uvicorn main:app --reload
```

L'API est accessible sur `http://localhost:8000`.

---

## Variables d'environnement

| Variable | Défaut | Description |
|---|---|---|
| `DB_HOST` | `localhost` | Hôte PostgreSQL |
| `DB_USER` | `postgres` | Utilisateur BDD |
| `DB_PASSWORD` | `postgres` | Mot de passe BDD |
| `DB_NAME` | `ecommerce` | Nom de la base |
| `DB_PORT` | `5432` | Port PostgreSQL |
| `JWT_SECRET` | *(clé auto-générée)* | Secret de signature des tokens |
| `JWT_EXPIRE_HOURS` | `24` | Durée de validité du JWT (en heures) |

---

## Endpoints

### 1. Inscription — Envoi du code d'activation

**`POST /users/register/envoyer_code`**

Vérifie que l'email n'est pas déjà utilisé, puis envoie un code à 6 chiffres par mail (valable 15 minutes).

**Body :**
```json
{
  "email": "jean.dupont@example.com"
}
```

**Réponse `201` :**
```json
{
  "id": "jean.dupont@example.com",
  "message": "Veuillez recopier le code dans le mail reçu."
}
```

**Erreur `400`** — si l'email est déjà enregistré :
```json
{
  "detail": "Un compte avec cet email existe déjà. Veuillez vous connecter."
}
```

---

### 2. Inscription — Activation du compte

**`POST /users/activer`**

Valide le code reçu par mail et crée le compte définitif.

**Body :**
```json
{
  "email": "jean.dupont@example.com",
  "nom": "Dupont",
  "prenom": "Jean",
  "mot_de_passe": "MonMotDePasse123",
  "code": 482910
}
```

**Réponse `200` :**
```json
{
  "message": "Compte activé, vous pouvez maintenant vous connecter."
}
```

**Erreur `400`** — si le code est incorrect ou expiré :
```json
{
  "detail": "Code incorrect."
}
```

---

### 3. Connexion

**`POST /users/connection`**

Authentifie l'utilisateur et retourne un token JWT.

**Body :**
```json
{
  "email": "jean.dupont@example.com",
  "mot_de_passe": "MonMotDePasse123"
}
```

**Réponse `200` :**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Erreur `403`** — si les identifiants sont incorrects :
```json
{
  "detail": "Email ou mot de passe incorrect."
}
```

> Le token est valable 24 heures par défaut (configurable via `JWT_EXPIRE_HOURS`). À inclure dans le header `Authorization` des endpoints protégés.

---

### 4. Modification du profil *(authentifié)*

**`PUT /users/profile`**

Met à jour le nom et/ou le prénom de l'utilisateur connecté. L'email ne peut pas être modifié.

**Header requis :**
```
Authorization: Bearer <token>
```

**Body :**
```json
{
  "nom": "Martin",
  "prenom": "Jean"
}
```

Les champs sont optionnels : seuls les champs renseignés seront mis à jour.

**Réponse `200` :**
```json
{
  "message": "Informations mises à jour avec succès."
}
```

**Erreur `403`** — si le token est absent, invalide ou expiré :
```json
{
  "detail": "Token expiré. Veuillez vous reconnecter."
}
```

---

### 5. Mot de passe oublié — Envoi du code

**`POST /users/envoyer_code_changement_mdp`**

Envoie un code de réinitialisation par mail si l'adresse est connue.

**Body :**
```json
{
  "email": "jean.dupont@example.com"
}
```

**Réponse `200` :**
```json
{
  "message": "Veuillez recopier le code dans le mail reçu pour changer votre mot de passe."
}
```

**Erreur `404`** — si l'email est inconnu :
```json
{
  "detail": "Aucun compte trouvé pour cet email."
}
```

---

### 6. Réinitialisation du mot de passe

**`PUT /users/modifier_mdp`**

Valide le code reçu par mail et enregistre le nouveau mot de passe.

**Body :**
```json
{
  "email": "jean.dupont@example.com",
  "code": 739201,
  "nouveau_mot_de_passe": "NouveauMotDePasse456"
}
```

**Réponse `200` :**
```json
{
  "message": "Mot de passe changé avec succès."
}
```

**Erreur `403`** — si le code est invalide ou qu'aucune demande n'est en cours :
```json
{
  "detail": "Code incorrect."
}
```

---

## Flux complet d'utilisation

```
1. POST /users/register/envoyer_code   → reçoit un code par mail
2. POST /users/activer                 → active le compte avec le code
3. POST /users/connection              → récupère un token JWT
4. PUT  /users/profile                 → modifie son profil (token requis)

En cas d'oubli de mot de passe :
5. POST /users/envoyer_code_changement_mdp  → reçoit un code par mail
6. PUT  /users/modifier_mdp                 → change le mot de passe avec le code
```

---

## Documentation interactive

FastAPI génère automatiquement une interface Swagger accessible à :

```
http://localhost:8000/docs
```
>>>>>>> origin/Micro-service_Utilisateurs
