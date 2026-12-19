import re
import threading
import time

from ..models import User
from . import telegram

TEXT_RE = re.compile(r'\{\s*text\s*:\s*["“«](.*?)["”»]\s*\}', re.S | re.I)
BUTTON_RE = re.compile(r'\{\s*button\s*:\s*["“«](.*?)["”»]\s*\}', re.S | re.I)

HELP = (
    "Send the post as one message (photo is optional), with the caption in this form:\n\n"
    '{text: "Post text"}\n{button: "Open"}\n\n'
    "Bold/italic formatting is kept. The button opens the mini app. "
    "The post goes out to all users right away."
)


def _u16_offsets(s):
    offs, n = [], 0
    for ch in s:
        offs.append(n)
        n += 2 if ord(ch) > 0xFFFF else 1
    offs.append(n)
    return offs


def parse(raw, entities):
    """Return (text, entities, button) or None when the message is not a post."""
    t, b = TEXT_RE.search(raw or ""), BUTTON_RE.search(raw or "")
    if not t:
        return None
    offs = _u16_offsets(raw)
    start, end = offs[t.start(1)], offs[t.end(1)]
    ents = []
    for e in entities or []:
        if e["offset"] >= start and e["offset"] + e["length"] <= end:
            ents.append({**e, "offset": e["offset"] - start})
    return t.group(1), ents, (b.group(1) if b else None)


def broadcast(app, token, webapp_url, message, parsed, notify_chat):
    text, ents, button = parsed
    markup = {"inline_keyboard": [[{"text": button, "web_app": {"url": webapp_url}}]]} if button and webapp_url else None
    import json

    photo = (message.get("photo") or [None])[-1]
    with app.app_context():
        ids = [u.id for u in User.query.all()]
    ok = 0
    for uid in ids:
        data = {"chat_id": uid}
        if markup:
            data["reply_markup"] = json.dumps(markup)
        if photo:
            data.update(photo=photo["file_id"], caption=text, caption_entities=json.dumps(ents))
            res = telegram.call(token, "sendPhoto", data)
        else:
            data.update(text=text, entities=json.dumps(ents))
            res = telegram.call(token, "sendMessage", data)
        ok += bool(res.get("ok"))
        time.sleep(0.05)
    telegram.send_message(token, notify_chat, f"Post delivered: {ok}/{len(ids)}")


def start_broadcast(app, *args):
    threading.Thread(target=broadcast, args=(app, *args), daemon=True).start()
