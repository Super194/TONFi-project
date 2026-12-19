import json
import logging

import requests

log = logging.getLogger(__name__)

API = "https://api.telegram.org/bot{token}/{method}"


def call(token, method, data=None, files=None):
    try:
        resp = requests.post(API.format(token=token, method=method), data=data, files=files, timeout=15).json()
    except (requests.RequestException, ValueError) as e:
        log.error("telegram %s failed: %s", method, e)
        return {"ok": False}
    if not resp.get("ok"):
        log.error("telegram %s rejected: %s", method, resp.get("description"))
    return resp


def send_photo(token, chat_id, path, caption, markup):
    with open(path, "rb") as photo:
        return call(token, "sendPhoto", {"chat_id": chat_id, "caption": caption, "reply_markup": json.dumps(markup)}, {"photo": photo})


def send_message(token, chat_id, text):
    return call(token, "sendMessage", {"chat_id": chat_id, "text": text})
