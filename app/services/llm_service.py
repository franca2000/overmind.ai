import os
from typing import List, Optional

from openai import OpenAI

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client: Optional[OpenAI] = None
if OPENAI_API_KEY:
    client = OpenAI()


def summarize_with_llm(query: str, snippets: List[str], language: str = "es") -> Optional[str]:
    """
    Usa un LLM (OpenAI) para generar un resumen prolijo en base a:
      - la query original
      - fragmentos de contenido extraídos de la web

    Si no hay API key configurada o algo sale mal, devuelve None.
    """
    if client is None:
        print("[Overmind] OPENAI_API_KEY no configurada, usando fallback.")
        return None

    # Limitamos la cantidad de texto para no pasarnos de tokens
    joined_snippets = "\n\n".join(snippets[:8])
    if len(joined_snippets) > 8000:
        joined_snippets = joined_snippets[:8000]

    system_msg = (
        "Eres Overmind.ai, un motor de investigación web. "
        "Tu tarea es leer el contenido provisto y generar un informe claro, "
        "estructurado y conciso para un usuario profesional. "
        "Siempre responde en el idioma pedido (es/en) y menciona ideas clave, "
        "oportunidades, riesgos y contexto general."
    )

    user_msg = (
        f"Consulta del usuario ({language}): {query}\n\n"
        f"Contenido recopilado de la web:\n\n{joined_snippets}\n\n"
        "Por favor, genera un resumen estructurado con:\n"
        "- Contexto general\n"
        "- Datos y tendencias clave\n"
        "- Oportunidades de negocio\n"
        "- Riesgos o desafíos\n"
        "- Conclusión práctica\n"
    )

    try:
        completion = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg},
            ],
            temperature=0.3,
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"[Overmind] Error al llamar al LLM: {e}")
        return None
