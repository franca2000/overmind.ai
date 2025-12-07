from typing import Optional

import httpx
from bs4 import BeautifulSoup


def extract_text_from_html(html: str, max_chars: int = 2000) -> str:
    """
    Limpia HTML y devuelve texto plano limitado a max_chars.
    """
    soup = BeautifulSoup(html, "html.parser")

    # Eliminar scripts, estilos, etc.
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator=" ")
    # Normalizar espacios
    text = " ".join(text.split())

    if len(text) > max_chars:
        return text[:max_chars] + "..."
    return text


async def fetch_page_text(url: str, timeout: int = 15) -> Optional[str]:
    """
    Descarga una URL y devuelve texto limpio, o None si algo falla.
    """
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.get(url, follow_redirects=True)
            resp.raise_for_status()
    except Exception as e:
        print(f"[Overmind] Error al obtener {url}: {e}")
        return None

    return extract_text_from_html(resp.text)
