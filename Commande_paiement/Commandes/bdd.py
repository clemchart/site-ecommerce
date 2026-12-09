from sqlalchemy import select
from sqlalchemy.orm import Session
from main import engine
from schemas import DBCommande
from datetime import datetime

class DBCommandeManager:
    def add_Commande (self, user_id, Articles):
        with Session(engine) as session:
            date = str(datetime.now())
            nb_item = len(Articles)
            total_price = 0
            for article in Articles:
                total_price += article.prix * article.nombre
            new_cmd = DBCommande(user_id=user_id, date=date, nb_items=nb_item, total_price=total_price)
            session.add(new_cmd)
            session.commit()
            return True

    def liste_commandes (self, user_id):
        with Session(engine) as session:
            requete = select(DBCommande).where(DBCommande.user_id == user_id)
            return session.scalars(requete).all() 
    
    def get_commande (self, order_id):
        with Session(engine) as session:
            requete = select(DBCommande).where(DBCommande.order_id == order_id)        
            return session.scalars(requete).first() 

manager=DBCommandeManager()