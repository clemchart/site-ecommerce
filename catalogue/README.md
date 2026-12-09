# Catalogue

Microservice catalogue écrit en **FastAPI**.

- Base URL catalogue: `http://127.0.0.1:5003`
- Base de données: PostgreSQL partagée avec le service login
- Tables créées au démarrage via `catalogue/create_tables.py`

## Endpoints

- `GET /health`
- `GET /home-content`
- `GET /articles`
- `GET /articles/{id}`
- `POST /articles` protégé par JWT Bearer

## Lancement

Depuis `database/`:

```bash
docker-compose up -d --build
```
