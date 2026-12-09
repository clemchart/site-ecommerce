import os

# services
SERVICES = {
    "/users":         "http://utilisateurs:8000",
    "/articles":      "http://catalogue:8000",
    "/home-content":  "http://catalogue:8000",
    "/panier":        "http://panier:8000",     
    "/orders":       "http://commande:8000",
    "/paiement": "http://paiement:8000",
}

# Secret partage avec le service Utilisateurs pour signer les JWT.
JWT_SECRET = os.environ.get("JWT_SECRET", "dev-secret")

# Routes accessibles SANS etre connecté.
PUBLIC_ROUTES = [
    "/users/register/envoyer_code",         
    "/users/activer",           
    "/users/connection",        
    "/users/envoyer_code_changement_mdp",  
    "/home-content",
    "/articles",
    "/health",
    "/users/refresh_token",
    "/users/logout",
]