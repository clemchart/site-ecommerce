from main import app
from fastapi import HTTPException
from bdd import manager
import requests


# Retourne tous les articles du panier d'un utilisateur
@app.get("/panier")
def get_panier(id_user):
    return manager.get_panier(id_user)


# Ajoute un article au panier (incrémente la quantité s'il existe déjà)
@app.post("/panier/item")
def add_item(id_user, id_article, nombre: int = 1):
    manager.add_item(id_user, id_article, nombre)
    return HTTPException(status_code=201, detail="Article ajouté")


# Met à jour la quantité d'un article existant dans le panier
@app.put("/panier/item")
def update_item(id_user, id_article, nombre: int):
    if manager.update_item(id_user, id_article, nombre):
        return {"message": "Quantité mise à jour"}
    else:
        raise HTTPException(status_code=404, detail="Article non trouvé dans le panier")


# Supprime un article du panier
@app.delete("/panier/item")
def remove_item(id_user, id_article):
    if manager.remove_item(id_user, id_article):
        return {"message": "Article supprimé"}
    else:
        raise HTTPException(status_code=404, detail="Article non trouvé dans le panier")


# Vide entièrement le panier d'un utilisateur
@app.delete("/panier")
def clear_panier(id_user):
    manager.clear_panier(id_user)
    return {"message": "Panier vidé"}


# Valide le panier en transmettant les articles au service Commandes
@app.post("/panier/valider")
def passer_commande(id_user):
    articles = manager.get_panier(id_user)
    if not articles:
        raise HTTPException(status_code=400, detail="Le panier est vide")
    request = requests.post("http://commande:8000/orders", json=articles, params={"id_user": id_user})
    if request.status_code == 201:
        return HTTPException(status_code=201, detail="Commande créée avec succès")
    else:
        return HTTPException(status_code=400, detail="Erreur lors de la création de la commande")
