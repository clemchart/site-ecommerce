from pydantic import BaseModel
from typing import Optional


class UserCreate(BaseModel):
    """Body attendu pour la création d'un utilisateur."""
    email: str
    nom: Optional[str] = None
    prenom: Optional[str] = None
    mot_de_passe: Optional[str] = None
    code: Optional[int] = None


class UserConnect(BaseModel):
    """Body attendu pour la connexion d'un utilisateur."""
    email: str
    mot_de_passe: str


class Code(BaseModel):
    """Body attendu pour l'envoi d'un code de changement de mot de passe."""
    code: int


class ModifierMdp(BaseModel):
    """Body attendu pour le changement de mot de passe."""
    email: str
    code: Optional[int] = None
    nouveau_mot_de_passe: Optional[str] = None

class UserUpdate(BaseModel):
    nom: Optional[str] = None
    prenom: Optional[str] = None