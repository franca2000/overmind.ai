from datetime import datetime, timedelta
from typing import Dict, Literal, Tuple, Optional


class SimpleRateLimiter:
    """
    Rate limiter en memoria por API key.
    - Ventana de 1 minuto
    - Ventana diaria
    """

    def __init__(self, max_requests_per_minute: int = 30, max_requests_per_day: int = 2000):
        self.max_per_minute = max_requests_per_minute
        self.max_per_day = max_requests_per_day
        # state[api_key] = {
        #   "minute_start": datetime,
        #   "minute_count": int,
        #   "day_start": date,
        #   "day_count": int,
        # }
        self.state: Dict[str, Dict] = {}

    def check(
        self, api_key: str
    ) -> Tuple[bool, Optional[Literal["minute", "day"]], Optional[int], Dict]:
        """
        Devuelve:
          - allowed (bool)
          - window ("minute" | "day" | None)
          - retry_after (segundos) o None
          - entry (estado actual para headers)
        """
        now = datetime.utcnow()
        minute_now = now.replace(second=0, microsecond=0)
        day_now = now.date()

        entry = self.state.get(api_key)
        if not entry:
            entry = {
                "minute_start": minute_now,
                "minute_count": 0,
                "day_start": day_now,
                "day_count": 0,
            }

        # Reset de ventana de minuto
        if entry["minute_start"] != minute_now:
            entry["minute_start"] = minute_now
            entry["minute_count"] = 0

        # Reset de ventana diaria
        if entry["day_start"] != day_now:
            entry["day_start"] = day_now
            entry["day_count"] = 0

        # Chequeo de límites
        if entry["minute_count"] >= self.max_per_minute:
            # Próximo minuto
            retry_after = 60
            return False, "minute", retry_after, entry

        if entry["day_count"] >= self.max_per_day:
            # Tiempo hasta medianoche UTC
            tomorrow = datetime.combine(day_now + timedelta(days=1), datetime.min.time())
            retry_after = int((tomorrow - now).total_seconds())
            return False, "day", retry_after, entry

        # Si pasó los chequeos, incrementamos contadores
        entry["minute_count"] += 1
        entry["day_count"] += 1
        self.state[api_key] = entry

        return True, None, None, entry


# Instancia global a usar en el middleware
rate_limiter = SimpleRateLimiter(
    max_requests_per_minute=30,   # FREE tier: 30 req/min
    max_requests_per_day=2000,    # FREE tier: 2000 req/día
)
