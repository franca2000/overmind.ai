import json
from datetime import datetime, date
from pathlib import Path
from typing import Dict, Any, List

# Ruta del archivo de logs (../logs/usage.log relativo a este archivo)
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_FILE = LOG_DIR / "usage.log"

# Precios del modelo pay-as-you-go (puedes ajustarlos cuando quieras)
PRICE_PER_RESEARCH_TASK = 0.20 / 1000  # USD por cada research task
PRICE_PER_DOCUMENT = 0.002             # USD por cada documento analizado

LOG_DIR.mkdir(exist_ok=True)


def calculate_cost(max_documents: int) -> float:
    """
    Calcula un costo estimado para una tarea de investigación.
    Por ahora:
      - 1 research task
      - max_documents documentos potenciales
    """
    research_cost = PRICE_PER_RESEARCH_TASK * 1
    docs_cost = PRICE_PER_DOCUMENT * max_documents
    total = research_cost + docs_cost
    return round(total, 6)


def log_research_usage(payload: Dict[str, Any], task_id: str, cost_usd: float, api_key: str | None) -> None:
    """
    Registra en un archivo .log el uso de la API.
    Cada línea es un JSON independiente (formato JSONL).
    """
    log_entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "task_id": task_id,
        "type": "research_task",
        "api_key": api_key,
        "query": payload.get("query"),
        "max_documents": payload.get("max_documents"),
        "depth": payload.get("depth"),
        "language": payload.get("language"),
        "cost_usd": cost_usd,
    }

    try:
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry) + "\n")
    except Exception as e:
        print(f"[Overmind] Error al escribir usage.log: {e}")


def _read_all_logs() -> List[Dict[str, Any]]:
    if not LOG_FILE.exists():
        return []
    entries: List[Dict[str, Any]] = []
    with LOG_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return entries


def get_usage_summary(api_key: str) -> Dict[str, Any]:
    """
    Devuelve un resumen de uso para una API key:
      - total_requests
      - total_cost_usd
      - requests_today
      - cost_today_usd
    """
    logs = _read_all_logs()
    today_str = date.today().isoformat()

    total_requests = 0
    total_cost = 0.0
    requests_today = 0
    cost_today = 0.0

    for entry in logs:
        if entry.get("api_key") != api_key:
            continue

        total_requests += 1
        total_cost += float(entry.get("cost_usd", 0.0))

        ts = entry.get("timestamp", "")
        if ts.startswith(today_str):
            requests_today += 1
            cost_today += float(entry.get("cost_usd", 0.0))

    return {
        "api_key": api_key,
        "total_requests": total_requests,
        "total_cost_usd": round(total_cost, 6),
        "requests_today": requests_today,
        "cost_today_usd": round(cost_today, 6),
    }

