from fastapi import FastAPI
from sqlalchemy import create_engine
from schemas import Base

app = FastAPI()

DB_URL ="panier.db"
engine = create_engine(f"sqlite:///{DB_URL}", echo=False)

Base.metadata.create_all(engine)
