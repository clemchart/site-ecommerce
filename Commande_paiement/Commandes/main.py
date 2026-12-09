from fastapi import FastAPI
from sqlalchemy import create_engine
from schemas import Base

app = FastAPI()

db_name = "commandes.db"
engine = create_engine(f"sqlite:///{db_name}", echo=False)
Base.metadata.create_all(engine)

from api import *