"""
Forward des requetes vers les microservices.
Synchrone (comme dans le TP4 avec httpx.get).
"""
import httpx
from fastapi import HTTPException
from fastapi.responses import Response

from config import SERVICES


def find_service(path):
    """Trouve l'URL du service qui gere ce path."""
    for prefix, url in SERVICES.items():
        if path.startswith(prefix):
            return url
    return None


def forward(method, path, headers, body, params):
    """Envoie la requete au bon service et renvoie sa reponse."""
    service_url = find_service(path)
    if service_url is None:
        raise HTTPException(status_code=404, detail="Service introuvable")

    # On enleve 'host' des headers : httpx va le recalculer correctement.
    headers = {k: v for k, v in headers.items() if k.lower() != "host"}

    url = service_url + path

    try:
        response = httpx.request(
            method=method,
            url=url,
            headers=headers,
            content=body,
            params=params,
            timeout=10.0,
        )
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Service injoignable")

    # On renvoie la reponse du service (status + body) tel quel au client
    return Response(
        content=response.content,
        status_code=response.status_code,
    )
