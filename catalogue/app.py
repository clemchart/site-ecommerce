import json
import os

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy import Boolean, Column, DateTime, Integer, Numeric, String, Text, JSON, ARRAY, asc, create_engine, desc, func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from fastapi.staticfiles import StaticFiles


DB_HOST = os.getenv("DB_HOST", "postgres")
DB_USER = os.getenv("DB_USER", "ecommerce_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "root")
DB_NAME = os.getenv("DB_NAME", "ecommerce")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

app = FastAPI(title="Catalogue Service", version="1.0.0")

app.mount("/public", StaticFiles(directory="Public"), name="public")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
bearer_scheme = HTTPBearer(auto_error=False)


class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    description = Column(Text)
    image_url = Column(Text)
    photos = Column(ARRAY(String), default=[])
    extra_info = Column(JSON, default={})
    featured = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)


class ArticleCreate(BaseModel):
    name: str
    category: str = "Divers"
    price: float
    description: str | None = None
    image_url: str | None = None
    photos: object = []
    extra_info: object = {}
    featured: bool = False


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def json_to_storage(value, default):
    """Passe-through depuis que JSON/ARRAY sont maintenant natifs."""
    return value if value is not None else default


def storage_to_json(value, default):
    """Passe-through depuis que JSON/ARRAY sont maintenant natifs."""
    return value if value is not None else default


def get_current_claims(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Jeton manquant")
    try:
        return jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Jeton expiré") from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Jeton invalide") from exc


@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok", "service": "catalogue"}


@app.get("/home-content")
def home_content(db: Session = Depends(get_db)):
    try:
        rows = (
            db.query(Article)
            .filter(Article.featured.is_(True))
            .order_by(desc(Article.created_at))
            .limit(10)
            .all()
        )
        return [
            {"title": row.name, "image_url": row.image_url, "description": row.description}
            for row in rows
        ]
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Erreur interne du serveur: {exc}") from exc


@app.get("/articles")
def list_articles(category: str = None, page: int = 1, limit: int = 10, sort: str = "name", order: str = "asc", db: Session = Depends(get_db)):
    try:
        page = 1 if page is None or page < 1 else page
        limit = 10 if limit is None or limit < 1 else min(limit, 50)
        sort = sort if sort in {"name", "price"} else "name"
        order = order.lower() if order.lower() in {"asc", "desc"} else "asc"

        sort_map = {"name": Article.name, "price": Article.price}
        sort_column = sort_map[sort]
        order_clause = desc(sort_column) if order == "desc" else asc(sort_column)

        query = db.query(Article)

        if category:
            query = query.filter(Article.category == category)

        
        articles = (
            query.order_by(order_clause)
            .offset((page - 1) * limit)
            .limit(limit)
            .all()
        )

        total_items = query.count()
        total_pages = (total_items + limit - 1) // limit if total_items else 0

        return {
            "page": page,
            "total_pages": total_pages,
            "articles": [
                {
                    "id": article.id,
                    "name": article.name,
                    "price": float(article.price),
                    "image_url": article.image_url,
                }
                for article in articles
            ],
        }
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Erreur interne du serveur: {exc}") from exc


@app.get("/articles/{article_id}")
def get_article(article_id: int, db: Session = Depends(get_db)):
    try:
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article non trouvé")

        return {
            "id": article.id,
            "name": article.name,
            "category": article.category,
            "price": float(article.price),
            "description": article.description,
            "image_url": article.image_url,
            "photos": storage_to_json(article.photos, []),
            "extra_info": storage_to_json(article.extra_info, {}),
        }
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Erreur interne du serveur: {exc}") from exc


@app.post("/articles", status_code=status.HTTP_201_CREATED)
def create_article(payload: ArticleCreate, _claims: dict = Depends(get_current_claims), db: Session = Depends(get_db)):
    try:
        article = Article(
            name=payload.name,
            category=payload.category,
            price=payload.price,
            description=payload.description,
            image_url=payload.image_url,
            photos=json_to_storage(payload.photos, []),
            extra_info=json_to_storage(payload.extra_info, {}),
            featured=payload.featured,
        )
        db.add(article)
        db.commit()
        db.refresh(article)
        return {"id": article.id, "message": "Article créé"}
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Conflit de données") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Erreur interne du serveur: {exc}") from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
