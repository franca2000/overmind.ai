import os
import json
import secrets
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict

# Ruta al archivo donde guardamos las API keys
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
API_KEYS_FILE = DATA_DIR / "api_keys.json"


def _load_api_keys() -> Dict[str, Dict]:
    if not API_KEYS_FILE.exists():
        return {}
    try:
        with API_KEYS_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}


def _save_api_keys(data: Dict[str, Dict]):
    with API_KEYS_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def generate_api_key(owner: str = "default_user") -> str:
    """
    Genera una API Key y la almacena.
    Formato: om_sk_<32 chars>
    """
    key = "om_sk_" + secrets.token_hex(16)

    data = _load_api_keys()
    data[key] = {
        "created_at": datetime.utcnow().isoformat() + "Z",
        "active": True,
        "owner": owner
    }
    _save_api_keys(data)

    return key


def validate_api_key(key: str) -> bool:
    """
    Verifica si la API key existe y está activa.
    """
    data = _load_api_keys()
    info = data.get(key)
    if not info:
        return False
    return info.get("active", False)


def deactivate_api_key(key: str) -> bool:
    """
    Desactiva una API key existente.
    """
    data = _load_api_keys()
    if key not in data:
        return False
    data[key]["active"] = False
    _save_api_keys(data)
    return True
