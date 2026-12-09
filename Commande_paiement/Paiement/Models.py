from pydantic import BaseModel
from typing import Optional

class PaymentRequest(BaseModel):
    order_id: int
    date: str  
    nb_items : int
    total_price : float

class PaymentResponse(BaseModel):
    order_id: int
    status: str
    transaction_id: Optional[str] = None
    message: str

class ManualPaymentRequest(BaseModel):
    order_id: int
    card_number: str
    expiry_date: str
    cvv: str
    nom_facturation: str 
    adresse_facturation: str