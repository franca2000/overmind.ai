from fastapi import APIRouter, Request
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime

from app.services.usage_service import calculate_cost, log_research_usage
from app.services.search_service import web_search
from app.services.crawl_service import fetch_page_text
from app.services.llm_service import summarize_with_llm

router = APIRouter()


class Source(BaseModel):
    url: str
    title: Optional[str] = None
    snippet: Optional[str] = None
    # Texto breve y truncado (preview) para devolver al cliente
    content_preview: Optional[str] = None


class ResearchRequest(BaseModel):
    query: str = Field(..., description="Pregunta o tema a investigar")
    max_documents: int = Field(
        20,
        ge=1,
        le=30,
        description="Cantidad máxima de documentos a analizar"
    )
    depth: int = Field(
        2,
        ge=1,
        le=5,
        description="Nivel de profundidad de la investigación"
    )
    language: str = Field(
        "es",
        description="Idioma preferido de la respuesta (es/en)"
    )


class ResearchResponse(BaseModel):
    task_id: str
    status: str
    query: str
    summary: str
    sources: List[Source]
    created_at: datetime
    cost_estimate_usd: float


@router.get("/health")
async def healthcheck():
    return {"status": "ok", "service": "Overmind Research API"}


@router.post("/", response_model=ResearchResponse)
async def research(request: Request, body: ResearchRequest):
    """
    Flujo MVP de Overmind.ai:

      1) Busca resultados web para la query.
      2) Descarga cada página y extrae texto.
      3) Intenta generar un resumen con LLM (con fallback simple si no hay LLM).
      4) Registra el uso y el costo estimado, asociado a la API key.
      5) Devuelve fuentes con previews acotados, aptos para consumo por clientes.
    """
    fake_task_id = f"rt_{uuid.uuid4().hex[:12]}"
    cost = calculate_cost(body.max_documents)

    # API key asociada a la request (seteada por el middleware)
    api_key = getattr(request.state, "api_key", None)

    # Log de uso (modelo pay-as-you-go)
    log_research_usage(body.model_dump(), fake_task_id, cost, api_key)

    # 1) Buscar en la web
    search_results = await web_search(body.query, num_results=body.max_documents)

    sources: List[Source] = []

    # 2) Para cada resultado, intentar descargar texto
    for item in search_results:
        url = item.get("url")
        title = item.get("title")
        snippet = item.get("snippet")

        # Texto completo descargado de la página
        content_full = await fetch_page_text(url) if url else None

        # Lo que exponemos al cliente: preview truncado
        preview = None
        if content_full:
            preview = content_full[:400] + ("..." if len(content_full) > 400 else "")

        sources.append(
            Source(
                url=url,
                title=title,
                snippet=snippet,
                content_preview=preview,
            )
        )

    # 3) Intentar generar un resumen con LLM
    snippets_for_llm: List[str] = []
    for s in sources:
        if s.content_preview:
            snippets_for_llm.append(s.content_preview)
        elif s.snippet:
            snippets_for_llm.append(s.snippet)

    llm_summary = summarize_with_llm(
        query=body.query,
        snippets=snippets_for_llm,
        language=body.language,
    )

    # Fallback si el LLM no está disponible o no devolvió nada
    if llm_summary:
        summary_text = llm_summary
    else:
        if not sources:
            summary_text = (
                "Overmind.ai no pudo encontrar resultados o la API de búsqueda no está configurada.\n"
                "Verifica que SERPER_API_KEY y OPENAI_API_KEY estén seteadas en las variables de entorno."
            )
        else:
            bullets = []
            for s in sources[:5]:
                fragment = s.content_preview or s.snippet or ""
                if fragment:
                    bullets.append(f"- {fragment[:220]}")
            summary_text = (
                f"Resumen inicial basado en {len(sources)} fuentes web.\n\n"
                + "\n".join(bullets)
            )

    return ResearchResponse(
        task_id=fake_task_id,
        status="completed",
        query=body.query,
        summary=summary_text,
        sources=sources,
        created_at=datetime.utcnow(),
        cost_estimate_usd=cost,
    )




