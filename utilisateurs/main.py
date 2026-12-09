from fastapi import FastAPI, HTTPException, Header, Depends
from sqlalchemy.orm import Session
from database import engine, Base, get_db
from schemas import UserCreate, UserConnect, UserUpdate, ModifierMdp
import services

#Création des tables dans la BDD
Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.post("/users/register/envoyer_code", status_code=201)
async def register_user(body: UserCreate, db: Session = Depends(get_db)):
    """Endpoint pour enregistrer un nouvel utilisateur
       Format attendu: {email: str}"""
    try:
        #Envoi du mail avec code d'activation si le mail n'est pas déjà utilisé
        user_mail = body.email
        services.mail_activation(user_mail, db)
        return {"id": user_mail, "message": "Veuillez recopier le code dans le mail reçu."}
    except services.UserAlreadyExists as e:
        raise HTTPException(status_code=400, detail=str(e))
    
@app.post("/users/activer")
async def activate_user(body: UserCreate, db_dure: Session = Depends(get_db)):
    """Endpoint pour activer un compte utilisateur via le token d'activation reçu par mail
       Format attendu: {email: str, nom: str, prenom: str, mot_de_passe: str, code: int}"""
    try:
        #Activation du compte si le code est correct
        services.activate_user(db_dure, body.nom, body.prenom, body.email, body.mot_de_passe, body.code)
        return {"message": "Compte activé, vous pouvez maintenant vous connecter."}
    except services.InvalidCode as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/users/connection")
async def connect_user(body: UserConnect, db: Session = Depends(get_db)):
    """Endpoint pour connecter un utilisateur et lui fournir un token d'authentification
       Format attendu: {email: str, mot_de_passe: str}"""
    try:
        #Renvoi du JWT si l'auth réussit
        jwt = services.connect_user(db, body.email, body.mot_de_passe)
        return jwt
    except services.InvalidCredentials as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.put("/users/profile")
async def update_user_profile(body: UserUpdate, authorization: str = Header(None), db: Session = Depends(get_db)):
    """Endpoint pour modifier le profil utilisateur
       Format attendu: {nom: str, prenom: str} (le mail ne peut pas être modifié)
       Nécessite un token d'authentification dans le header 'Authorization'"""
    try:
        #Vérification de l'utilisateur
        user_mail = services.verifier_token(authorization)
        # Mise à jour automatique du profil
        return services.update_user_profile(db, user_mail, body)
    except services.InvalidCredentials as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.post("/users/envoyer_code_changement_mdp")
async def envoyer_code_changement_mdp(body: ModifierMdp, db: Session = Depends(get_db)):
    """Endpoint pour envoyer un code de changement de mot de passe à un utilisateur
       Format attendu: {email: str}"""
    try:
        #Envoi du mail avec code de changement de mot de passe si le mail existe
        user_mail = body.email
        services.forgot_password(user_mail, db)
        return {"message": "Veuillez recopier le code dans le mail reçu pour changer votre mot de passe."}
    except services.UserNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.put("/users/modifier_mdp")
async def changer_mdp(body: ModifierMdp, db: Session = Depends(get_db)):
    """Endpoint pour changer le mot de passe d'un utilisateur (doit être connecté)
       Format attendu: {email: str, code: int, nouveau_mot_de_passe: str}"""
    try:
        #Changement du mot de passe si le code est bon
        services.reset_password(body.email, body.code, body.nouveau_mot_de_passe, db)
        return {"message": "Mot de passe changé avec succès."}
    except services.ResetTokenInvalid as e:
        raise HTTPException(status_code=403, detail=str(e))
    
@app.post("/users/refresh_token")
async def refresh_token(authorization: str = Header(None), db: Session = Depends(get_db)):
    """Endpoint pour rafraîchir un token d'authentification
       Nécessite un refresh token dans le header 'Authorization'"""
    try:
        #Vérification de l'utilisateur
        user_mail = services.verifier_token(authorization)
        #Renvoi d'un nouveau JWT si l'auth réussit
        jwt = services.refresh_token(db, authorization)
        return {"token": jwt}
    except services.InvalidCredentials as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.post("/users/logout")
async def logout(authorization: str = Header(None), db: Session = Depends(get_db)):
    """Endpoint pour déconnecter un utilisateur en invalidant son refresh token
       Nécessite un refresh token dans le header 'Authorization'"""
    try:
        #Vérification de l'utilisateur
        user_mail = services.verifier_token(authorization)
        #Suppression du refresh token de la BDD
        services.logout_user(db, authorization)
        return {"message": "Déconnexion réussie."}
    except services.InvalidCredentials as e:
        raise HTTPException(status_code=403, detail=str(e))