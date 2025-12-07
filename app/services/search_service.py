import os
from typing import List, Dict, Any, Optional

import httpx

# Para el MVP vamos a usar una API de búsqueda tipo Serper.dev (sobre Google).
# Tenés que crear una API key gratis y setearla como variable de entorno SERPER_API_KEY
# Ejemplo en PowerShell antes de levantar uvicorn:
#   $env:SERPER_API_KEY = "TU_API_KEY_AQUI"

SERPER_API_KEY = os.getenv("SERPER_API_KEY")
SERPER_URL = "https://google.serper.dev/search"


class SearchResult(Dict[str, Any]):
    """
    Simple alias para un dict con:
      - url
      - title
      - snippet
    """
    pass


async def web_search(query: str, num_results: int = 5) -> List[SearchResult]:
    """
    Ejecuta una búsqueda web usando la API de Serper (Google).
    Devuelve una lista de resultados con url, title y snippet.
    """
    if not SERPER_API_KEY:
        # Si no hay API key configurada, devolvemos una lista vacía
        # En el futuro podrías levantar una excepción custom.
        print("[Overmind] SERPER_API_KEY no configurada, retornando 0 resultados.")
        return []

    headers = {
        "X-API-KEY": SERPER_API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "q": query,
        "num": num_results
    }

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(SERPER_URL, headers=headers, json=payload)
            resp.raise_for_status()
    except Exception as e:
        print(f"[Overmind] Error en web_search: {e}")
        return []

    data = resp.json()

    # Serper devuelve resultados en data["organic"]
    organic = data.get("organic", [])
    results: List[SearchResult] = []

    for item in organic[:num_results]:
        results.append(
            SearchResult(
                url=item.get("link"),
                title=item.get("title"),
                snippet=item.get("snippet")
            )
        )

    return results
