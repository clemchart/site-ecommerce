from sqlalchemy import select
from sqlalchemy.orm import Session
from main import engine
from schemas import DBPanier
import requests

class DBPanierManager:
    def add_item(self, id_utilisateur, id_article, nombre=1):
        with Session(engine) as session:
            # Vérifie si l'article est déjà dans le panier
            requete = select(DBPanier).where(
                DBPanier.id_utilisateur == id_utilisateur,
                DBPanier.id_article == id_article
            )
            existing = session.scalars(requete).first()
            if existing:
                # Incrémente la quantité si l'article existe déjà
                existing.nombre += nombre
            else:
                new_item = DBPanier(id_utilisateur, id_article, nombre)
                session.add(new_item)
            session.commit()

    def remove_item(self, id_utilisateur, id_article):
        with Session(engine) as session:
            requete = select(DBPanier).where(
                DBPanier.id_utilisateur == id_utilisateur,
                DBPanier.id_article == id_article
            )
            item = session.scalars(requete).first()
            if item:
                session.delete(item)
                session.commit()
                return True
            return False  # Article introuvable

    def get_panier(self, id_utilisateur):
        with Session(engine) as session:
            requete = select(DBPanier).where(DBPanier.id_utilisateur == id_utilisateur)
            items = session.scalars(requete).all()
            result = []
            for item in items:
                # Récupère les détails de l'article depuis le service Catalogue
                article = requests.get(f"http://catalogue:8000/articles/{item.id_article}").json()
                result.append({
                    "id": item.id_article,
                    "prix": article["price"],
                    "nombre": item.nombre
                })
            return result

    def update_item(self, id_utilisateur, id_article, nombre):
        with Session(engine) as session:
            requete = select(DBPanier).where(
                DBPanier.id_utilisateur == id_utilisateur,
                DBPanier.id_article == id_article
            )
            item = session.scalars(requete).first()
            if item:
                item.nombre = nombre
                session.commit()
                return True
            return False  # Article introuvable

    def clear_panier(self, id_utilisateur):
        # Supprime tous les articles du panier un par un
        with Session(engine) as session:
            requete = select(DBPanier).where(DBPanier.id_utilisateur == id_utilisateur)
            items = session.scalars(requete).all()
            for item in items:
                session.delete(item)
            session.commit()

manager = DBPanierManager()
