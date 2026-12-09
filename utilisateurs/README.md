# API Authentification Utilisateur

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
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpFOHJ9..."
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

### 7. Rafraîchissement du token

**`POST /users/refresh_token`**

Génère un nouveau JWT à partir d'un refresh token valide.

**Header requis :**
```
Authorization: Bearer <refresh_token>
```

**Réponse `200` :**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Erreur `403`** — si le refresh token est absent, invalide ou expiré :
```json
{
  "detail": "Refresh token invalide."
}
```

---

### 8. Déconnexion

**`POST /users/logout`**

Invalide le refresh token en le supprimant de la base de données. Le JWT existant reste valide jusqu'à son expiration naturelle.

**Header requis :**
```
Authorization: Bearer <refresh_token>
```

**Réponse `200` :**
```json
{
  "message": "Déconnexion réussie."
}
```

**Erreur `403`** — si le refresh token est absent ou invalide :
```json
{
  "detail": "Refresh token invalide."
}
```

---

## Flux complet d'utilisation

```
1. POST /users/register/envoyer_code   → reçoit un code par mail
2. POST /users/activer                 → active le compte avec le code
3. POST /users/connection              → récupère un JWT + refresh token
4. PUT  /users/profile                 → modifie son profil (JWT requis)
5. POST /users/refresh_token           → obtient un nouveau JWT (refresh token requis)
6. POST /users/logout                  → invalide le refresh token

En cas d'oubli de mot de passe :
7. POST /users/envoyer_code_changement_mdp  → reçoit un code par mail
8. PUT  /users/modifier_mdp                 → change le mot de passe avec le code
```

---

## Documentation interactive

FastAPI génère automatiquement une interface Swagger accessible à :

```
http://localhost:8000/docs
```
