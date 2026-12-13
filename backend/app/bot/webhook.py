import hmac
import os

from flask import abort, current_app, request

from ..services import users
from . import bp, messages, telegram

BANNER = os.path.join(os.path.dirname(__file__), "..", "static", "welcome.jpg")


@bp.post("/webhook/<secret>")
def webhook(secret):
    cfg = current_app.config
    if not hmac.compare_digest(secret, cfg["WEBHOOK_SECRET"]):
        abort(404)
    update = request.get_json(silent=True) or {}
    message = update.get("message") or {}
    text = message.get("text", "")
    if text.startswith("/start") and message.get("from"):
        parts = text.split(maxsplit=1)
        users.get_or_create(message["from"], parts[1] if len(parts) > 1 else "")  # "ref<id>" registers the referral
        if cfg["BOT_TOKEN"] and not cfg["TESTING"]:
            telegram.send_photo(cfg["BOT_TOKEN"], message["chat"]["id"], BANNER, messages.WELCOME, messages.keyboard(cfg["WEBAPP_URL"]))
    query = update.get("callback_query")
    if query and query.get("data") == "info" and cfg["BOT_TOKEN"] and not cfg["TESTING"]:
        telegram.call(cfg["BOT_TOKEN"], "answerCallbackQuery", {"callback_query_id": query["id"]})
        telegram.send_message(cfg["BOT_TOKEN"], query["from"]["id"], messages.INFO_URL)
    return {"ok": True}
