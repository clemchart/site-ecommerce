from main import app
from fastapi import HTTPException
from model import *
from bdd import manager
import requests


@app.get("/orders", response_model=list[Commande])
def get_orders(id_user):
    try :
        return manager.liste_commandes(id_user)
    except Exception as e:
        raise HTTPException(status_code=401, detail=e)

@app.get("/orders/{order_id}", response_model=Commande)
def get_order(order_id: int):
    order = manager.get_commande(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable")
    return order

@app.post("/orders")
def create_order(id_user, Articles: list[Article]):
    if manager.add_Commande(id_user, Articles):
        raise HTTPException(status_code=201, detail="Commande créée avec succès")
    else:
        raise HTTPException(status_code=400, detail="Erreur lors de la création de la commande")