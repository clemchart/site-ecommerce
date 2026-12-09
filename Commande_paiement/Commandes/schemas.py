from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class DBCommande(Base):
    __tablename__ = "commandes"

    order_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(unique=False)
    date: Mapped[str] = mapped_column(String, nullable=False)
    nb_items: Mapped[int] = mapped_column(default=0)
    total_price: Mapped[float] = mapped_column(default=0.0)