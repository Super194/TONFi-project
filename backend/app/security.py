import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl


def validate_init_data(init_data, bot_token, max_age=86400):
    """Validate Telegram Mini App initData (https://core.telegram.org/bots/webapps#validating-data)."""
    if not init_data or not bot_token:
        raise ValueError("missing data")
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received = pairs.pop("hash", None)
    if not received:
        raise ValueError("no hash")
    check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received):
        raise ValueError("bad hash")
    if time.time() - int(pairs.get("auth_date", "0")) > max_age:
        raise ValueError("expired")
    return {"user": json.loads(pairs["user"]), "start_param": pairs.get("start_param", "")}
