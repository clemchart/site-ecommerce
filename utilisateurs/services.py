import os, random, smtplib, bcrypt, jwt
from datetime import datetime, timedelta, timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from sqlalchemy.orm import Session
from models import User, PendingUser, RefreshToken

class UserAlreadyExists(Exception):
    pass

class InvalidCode(Exception):
    pass

class InvalidCredentials(Exception):
    pass

class UserNotFound(Exception):
    """Aucun compte ne correspond à cet email."""
    pass

class ResetTokenInvalid(Exception):
    """Token de réinitialisation invalide, expiré ou déjà utilisé."""
    pass


JWT_SECRET   = os.getenv("JWT_SECRET")
JWT_ALGO     = "HS256"
JWT_EXPIRE_H = int(os.getenv("JWT_EXPIRE_HOURS"))
RJWT_EXPIRE_H = int(os.getenv("RJWT_EXPIRE_HOURS"))

GMAIL_USER = "mailapi7627@gmail.com"  # Adresse Gmail expéditeur
GMAIL_PASS = "ztamaropdkuldaue"       # Mot de passe d'application Google (16 caractères)

CODE_TTL_MIN = 15  # minutes


def _generate_numeric_code() -> int:
    """Code à 6 chiffres aléatoire."""
    return random.randint(100000, 999999)


def _hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _check_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


def _send_email(to_addr: str, subject: str, html_body: str) -> None:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = GMAIL_USER
    msg["To"]      = to_addr
    msg.attach(MIMEText(html_body, "html", "utf-8"))
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_USER, GMAIL_PASS)
        server.sendmail(GMAIL_USER, to_addr, msg.as_string())


def _make_jwt(user_id: int, email: str, refresh_token: bool) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub":   str(user_id),
        "email": email,
        "iat": int(now.timestamp()),
    "exp": int((now + timedelta(hours=JWT_EXPIRE_H)).timestamp()) if not refresh_token else int((now + timedelta(hours=RJWT_EXPIRE_H)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)

def verifier_token(bearer_token: str) -> str:
    """Vérifie le JWT et retourne l'email de l'utilisateur."""
    try:
        # Retirer le préfixe "Bearer " si présent
        if bearer_token.startswith("Bearer "):
            token = bearer_token[7:]
        else:
            token = bearer_token
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO]) 
        return payload.get("email")
    except jwt.ExpiredSignatureError:
        raise InvalidCredentials("Token expiré. Veuillez vous reconnecter.")
    except jwt.InvalidTokenError:
        raise InvalidCredentials("Token invalide. Veuillez vous reconnecter.")


# 1. Inscription — envoi du code par mail

def mail_activation(email: str, db: Session) -> None:
    """
    Vérifie que l'email n'existe pas déjà en base principale.
    Crée ou rafraîchit l'entrée temporaire et envoie le code.

    Raises:
        UserAlreadyExists: si l'email est déjà dans `users`.
    """
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise UserAlreadyExists(
            "Un compte avec cet email existe déjà. Veuillez vous connecter."
        )

    code    = _generate_numeric_code()
    expires_at = int((datetime.now() + timedelta(minutes=15)).timestamp())

    pending = db.query(PendingUser).filter(PendingUser.email == email).first()
    if pending:
        pending.code       = code
        pending.expires_at = expires_at
    else:
        pending = PendingUser(email=email, code=code, expires_at=expires_at)
        db.add(pending)
    db.commit()

    html = f"""
    <h2>Activation de votre compte</h2>
    <p>Voici votre code de vérification :</p>
    <h1 style="letter-spacing:8px; color:#2563eb;">{code}</h1>
    <p>Ce code est valable <strong>{CODE_TTL_MIN} minutes</strong>.</p>
    """
    _send_email(email, "Votre code d'activation", html)


# 2. Inscription — validation du code et création du compte définitif

def activate_user(
    db: Session,
    nom: str,
    prenom: str,
    email: str,
    mot_de_passe: str,
    code: int,
) -> None:
    """
    Vérifie le code saisi, puis crée l'utilisateur dans la base principale.

    Raises:
        InvalidCode: si le code est incorrect ou expiré.
    """
    pending = db.query(PendingUser).filter(PendingUser.email == email).first()

    if not pending:
        raise InvalidCode("Aucune demande d'inscription en attente pour cet email.")

    if int(datetime.now(timezone.utc).timestamp()) > pending.expires_at:
        db.delete(pending)
        db.commit()
        raise InvalidCode("Le code a expiré. Veuillez recommencer l'inscription.")

    if pending.code != code:
        raise InvalidCode("Code incorrect.")

    db.delete(pending)
    db.commit()

    new_user = User(
        nom           = nom,
        prenom        = prenom,
        email         = email,
        password_hash = _hash_password(mot_de_passe),
    )
    db.add(new_user)
    db.commit()


# 3. Connexion

def connect_user(db: Session, email: str, mot_de_passe: str) -> str:
    """
    Vérifie les identifiants et retourne un JWT.

    Raises:
        InvalidCredentials: si l'email est inconnu ou le mot de passe faux.
    """
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise InvalidCredentials("Email ou mot de passe incorrect.")

    if not _check_password(mot_de_passe, user.password_hash):
        raise InvalidCredentials("Email ou mot de passe incorrect.")
    
    refresh_token = _make_jwt(user.id, email, refresh_token=True)
    entree_refresh_token = RefreshToken(token=refresh_token, userid=user.id, user_email=email)
    db.add(entree_refresh_token)
    db.commit()

    return {"token": _make_jwt(user.id, email, refresh_token=False), "refresh_token": refresh_token}

def refresh_token(db: Session, refresh_token: str) -> str:
    """
    Génère un nouveau JWT pour l'utilisateur.

    Raises:
        InvalidCredentials: si l'email est inconnu.
    """
    bearer_token = refresh_token[7:] if refresh_token.startswith("Bearer ") else refresh_token
    token = db.query(RefreshToken).filter(RefreshToken.token == bearer_token).first()
    if not token:
        raise InvalidCredentials("Refresh token invalide.")
    return _make_jwt(token.userid, token.user_email, refresh_token=False)

def logout_user(db: Session, refresh_token: str) -> None:
    """
    Supprime le refresh token de la base, invalidant ainsi tous les JWT associés.
    """
    bearer_token = refresh_token[7:] if refresh_token.startswith("Bearer ") else refresh_token
    token = db.query(RefreshToken).filter(RefreshToken.token == bearer_token).first()
    if token:
        db.delete(token)
        db.commit()
    else:
        raise InvalidCredentials("Refresh token invalide.")

# 4. Mot de passe oublié — envoi du token à usage unique

def forgot_password(email: str, db: Session) -> None:
    """
    Vérifie que l'email existe, génère un code numérique et l'envoie.
    Stocke le code dans PendingUser (crée ou écrase l'entrée existante).

    Raises:
        UserNotFound: si aucun compte ne correspond à cet email.
    """
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise UserNotFound("Aucun compte trouvé pour cet email.")

    code = _generate_numeric_code()
    expires = datetime.now(timezone.utc) + timedelta(minutes=CODE_TTL_MIN)

    pending = db.query(PendingUser).filter(PendingUser.email == email).first()
    if pending:
        pending.code = code
        pending.expires_at = expires
    else:
        pending = PendingUser(email=email, code=code, expires_at=expires)
        db.add(pending)
    db.commit()

    html = f"""
    <h2>Réinitialisation de votre mot de passe</h2>
    <p>Bonjour {user.prenom},</p>
    <p>Voici votre code de réinitialisation :</p>
    <h1 style="letter-spacing:8px; color:#dc2626;">{code}</h1>
    <p>Si vous n'avez pas demandé de réinitialisation, ignorez ce message.</p>
    """
    _send_email(email, "Réinitialisation de votre mot de passe", html)


# 5. Réinitialisation du mot de passe

def reset_password(email: str, code: int, nouveau_mot_de_passe: str, db: Session) -> None:
    """
    Valide le code de réinitialisation et met à jour le mot de passe.

    Raises:
        ResetTokenInvalid: si le code est invalide ou si aucune demande n'est en cours.
    """
    pending = db.query(PendingUser).filter(PendingUser.email == email).first()

    if not pending:
        raise ResetTokenInvalid("Aucune demande de réinitialisation en cours pour cet email.")

    if pending.code != code:
        raise ResetTokenInvalid("Code incorrect.")

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise ResetTokenInvalid("Utilisateur introuvable.")

    user.password_hash = _hash_password(nouveau_mot_de_passe)
    db.delete(pending)
    db.commit()


def update_user_profile(db: Session, email: str, update_data) -> dict:
    """Met à jour les informations du profil utilisateur."""

    user = db.query(User).filter(User.email == email).first()
    user.nom = update_data.nom if update_data.nom else user.nom
    user.prenom = update_data.prenom if update_data.prenom else user.prenom

    db.commit()
    return {"message": "Informations mises à jour avec succès."}