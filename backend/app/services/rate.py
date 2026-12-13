import time

import requests

URL = "https://api.coingecko.com/api/v3/simple/price?ids=the-open-network&vs_currencies=usd"
TTL = 60  # seconds
_cache = {"usd": None, "ts": 0.0}


def get_usd(now=None):
    """GRAM (Toncoin) price in USD, cached. For display only: GRAM has no real value."""
    now = now or time.time()
    if _cache["usd"] and now - _cache["ts"] < TTL:
        return _cache["usd"]
    try:
        usd = float(requests.get(URL, timeout=5).json()["the-open-network"]["usd"])
        if usd > 0:
            _cache.update(usd=usd, ts=now)
    except Exception:  # network/format problems: keep serving the last known value
        pass
    return _cache["usd"]
