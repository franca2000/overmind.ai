# Overmind.ai – Deep Web Research API

> **Search + Crawl + Summarize con IA, vía una sola API.**  
> Enviás una query, Overmind busca en la web, extrae contenido de múltiples fuentes, lo resume con un LLM y te devuelve un informe estructurado + fuentes citadas.

---

## 🚀 ¿Qué es Overmind.ai?

Overmind.ai es una **API de investigación web** orientada a desarrolladores, agentes de IA y productos SaaS.

Dado un prompt como:

> "Oportunidades de negocio en estaciones de carga de autos eléctricos en Argentina"

Overmind:

1. Busca en la web (via motor externo tipo Serper / Google).
2. Descarga y limpia el contenido de las páginas relevantes.
3. Resume con un modelo de lenguaje (LLM).
4. Devuelve un **informe estructurado** + lista de fuentes.
5. Calcula un **costo estimado por uso** (pay-as-you-go).

---

## ✨ Funcionalidades clave

- 🔎 **Búsqueda web** orientada a investigación.
- 🕷️ **Crawling + extracción de texto** desde HTML real.
- 🧠 **Resumen con LLM** (OpenAI u otro backend compatible).
- 💳 **Modelo de negocio por uso** (cost_estimate_usd por request).
- 🔐 **API Keys por usuario**.
- 📊 **Endpoint de uso** para ver consumo por API key.
- 🚦 **Rate limiting** por minuto y por día.
- 🧱 **Error handling estándar**: respuestas de error estructuradas.

---

## 🧩 Arquitectura (MVP)

- Backend: **FastAPI** (Python)
- HTTP client: `httpx`
- HTML parsing: `beautifulsoup4`
- LLM: cliente de **OpenAI** (`gpt-4.1-mini` por defecto, configurable)
- Logs de uso: archivo JSONL `logs/usage.log`
- Auth: header `X-API-Key`
- Rate limiting: in-memory por API key

---

## 📦 Requisitos

- Python 3.11+ (recomendado)
- Cuenta y API Key de:
  - Proveedor de búsqueda (ej. [Serper](https://serper.dev))
  - Proveedor LLM (ej. OpenAI)

---

## ⚙️ Instalación y ejecución local

```bash
git clone https://github.com/tu-usuario/overmind.ai.git
cd overmind.ai/backend

# Crear entorno virtual
python -m venv venv
.\venv\Scripts\activate  # en Windows
# source venv/bin/activate  # en Linux/Mac

# Instalar dependencias
pip install -r requirements.txt
