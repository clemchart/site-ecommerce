from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped
from sqlalchemy import Integer


class Base(DeclarativeBase):
    pass


class DBPanier(Base):
    __tablename__ = "panier"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_utilisateur: Mapped[int] = mapped_column(Integer, nullable=False)
    id_article: Mapped[int] = mapped_column(Integer, nullable=False)
    nombre: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    def __init__(self, id_utilisateur, id_article, nombre=1):
        self.id_utilisateur = id_utilisateur
        self.id_article = id_article
        self.nombre = nombre
