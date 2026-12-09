from fastapi import FastAPI, Request, Header
from fastapi.middleware.cors import CORSMiddleware

from auth import verify_jwt, is_public
from proxy import forward


app = FastAPI(title="API Gateway SAE41")

#permet au site web d'appeler la gateway depuis un navigateur.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def gateway(path: str, request: Request, authorization: str = Header(default=None)):
    full_path = "/" + path

    # Verifier le JWT sauf pour les routes publiques.
    if not is_public(full_path):
        verify_jwt(authorization)

    # Lit le corps de la requete.
    body = await request.body()

    # Forwarder vers le bon service
    return forward(
        method=request.method,
        path=full_path,
        headers=dict(request.headers),
        body=body,
        params=dict(request.query_params),
    )
