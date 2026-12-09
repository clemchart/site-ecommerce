from main import app
from fastapi import HTTPException, Request
from Models import ManualPaymentRequest
from services import transaction
from fastapi.responses import HTMLResponse

import requests

@app.post("/paiement/checkout/{order_id}", status_code=201)
async def appel_paiement(order_id: int, info: ManualPaymentRequest, req: Request):
    
    # 1. Vérification de base (Mise en haut pour éviter un appel réseau inutile)
    if order_id <= 0:
        raise HTTPException(status_code=400, detail="Invalid order ID") 
        
    try: 
        # 2. On récupère le Token JWT envoyé par Postman
        jeton_securite = req.headers.get("Authorization")
        
        # 3. On prépare les headers pour montrer patte blanche à la Gateway
        headers_pour_gateway = {"Authorization": jeton_securite} if jeton_securite else {}

        # 4. On appelle la Gateway AVEC le token
        x = requests.get(
            f"http://gateway:8000/orders/{order_id}",
            headers=headers_pour_gateway
        )
        x.raise_for_status()
        total_price = x.json().get("total_price")
        
    except requests.exceptions.HTTPError as e:
        # Si la Gateway renvoie une erreur (ex: 401 ou 404)
        print(f"Erreur HTTP de la Gateway : {e}")
        raise HTTPException(status_code=x.status_code, detail="Erreur lors de la récupération de la commande")
    except Exception as e:
        # Si le conteneur est carrément éteint
        print(f"Erreur de connexion : {e}")
        raise HTTPException(status_code=503, detail="Service commande injoignable")
    
    # 5. Lancement de la transaction avec Stripe
    tentative = await transaction(total_price, info)

    # 6. Réponse finale selon le succès ou l'échec
    if tentative:
        return {
            "order_id": order_id,
            "status": "Commande confirmée",
            "message": "Paiement effectué"
        }
    else:
        raise HTTPException(status_code=401, detail="Paiement non effectué , erreur de paiement")