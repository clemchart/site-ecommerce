from pydantic import BaseModel

class Commande(BaseModel):
    order_id: int
    user_id:int
    date: str
    nb_items: int
    total_price: float

class Article(BaseModel):
    id: int
    prix: float
    nombre: int