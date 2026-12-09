import stripe 
from datetime import datetime as dt 
from Models import ManualPaymentRequest


stripe_key = "sk_test_51TTLdWA5fjHEzFLcK7RKKVm6FD0AyUm0nb4MO73dXVfIhRiR8KGXkaqHY9FQn2UVsAZ1oHAMxj11jKxBBEgrdT0500X88uSlUL"

stripe.api_key = stripe_key

#### CARTE SIMULATION ######
VALID_CARD = "1234 5678 1234 5678"
VALID_DATE = "12/26"
VALID_CVV = "123"




def load_stripe_key():
    try:
        # On ouvre le fichier en mode lecture
        with open("api_key.txt", "r") as f:
            # .strip() est crucial pour enlever les espaces ou retours à la ligne invisibles
            key = f.read().strip()
            if not key:
                raise ValueError("Le fichier api_key.txt est vide.")
            return key
    except FileNotFoundError:
        raise RuntimeError("ERREUR : api_key.txt introuvable. Le service ne peut pas fonctionner sans clé Stripe.")

#Stripe_key = load_stripe_key()

def is_card_expired(expiry_date: str) -> bool:
    """Vérifie si la carte est expirée par rapport à la date du jour."""
    try:
        # 1. On récupère le mois et l'année actuels
        now = dt.now()
        current_month = now.month
        current_year = now.year % 100  # On ne garde que les deux derniers chiffres (ex: 26)

        # 2. On découpe la date d'expiration "MM/YY"
        exp_month, exp_year = map(int, expiry_date.split('/'))

        # 3. Comparaison logique
        if exp_year < current_year:
            return True
        if exp_year == current_year and exp_month < current_month:
            return True
        
        return False
    except Exception:
        # Si le format est mauvais (ex: pas de slash), on considère comme invalide/expiré
        return True

def verify_manual_payment(card_info: ManualPaymentRequest):
    # On compare ce que le gars a écrit avec nos valeurs de test (avec la syntaxe Objet !)
    is_number_ok = card_info.card_number == VALID_CARD
    is_date_ok = card_info.expiry_date == VALID_DATE
    is_cvv_ok = card_info.cvv == VALID_CVV

    expired = is_card_expired(card_info.expiry_date)
    
    # On vérifie aussi que la carte n'est pas expirée
    if is_number_ok and is_date_ok and is_cvv_ok and not expired:
        return True
    return False


async def transaction(prix , info : ManualPaymentRequest) -> bool:
    
    is_valid = verify_manual_payment(info)
    if not is_valid :
        print("Echec : Carte invalide ou expirée . ")
        return False
        
    prix_arrondi = int(round(prix * 100))

    # 3. Création du paiement sur Stripe

    try:
        # Pour une démo, on utilise 'tok_visa' qui simule une carte valide

        payment_intent = stripe.PaymentIntent.create(
            amount=prix_arrondi,
            currency="eur",
            payment_method="pm_card_visa", # Méthode de test Visa

            confirm= True ,                  # Confirme le paiement 
            description=f"Commande {info.order_id} - Client: {info.nom_facturation}",
            automatic_payment_methods={"enabled": True, "allow_redirects": "never"}

        )
        
        # Si on arrive ici, le paiement est passé
        return True 

    except stripe.error.CardError as e:
        # La carte a été refusée (ex: pas assez d'argent)
        print(f"Refus bancaire : {e.error.message}")

        return False

    except Exception as e:
        # Erreur technique (mauvaise clé, problème réseau)

        print(f"Erreur technique : {e}")
        return False
 
