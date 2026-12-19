import hashlib
import hmac
import json
import time
from datetime import timedelta
from urllib.parse import urlencode

import pytest

from app.extensions import db
from app.models import User
from app.security import validate_init_data
from conftest import H


def post(client, path, uid=1, **body):
    return client.post("/api" + path, json=body, headers=H(uid))


def rewind(app, uid, seconds):
    with app.app_context():
        u = db.session.get(User, uid)
        u.last_tick -= timedelta(seconds=seconds)
        db.session.commit()


def test_auth_creates_user_with_demo_balance(client):
    s = post(client, "/auth").get_json()["state"]
    assert s["balance"] == 100.0 and not s["started"] and s["gh"] == 0


def test_requires_auth(client):
    assert client.post("/api/auth").status_code == 401


def test_claim_needs_minimum_then_works(client, app):
    post(client, "/auth")
    assert post(client, "/mining/start").get_json()["state"]["gh"] == 50
    r = post(client, "/mining/claim")
    assert r.status_code == 400 and r.get_json()["error"] == "Claim amount too small"
    rewind(app, 1, 200)  # 50 GH/s * 2.5e-6 * 200s = 0.025
    r = post(client, "/mining/claim").get_json()
    assert r["claimed"] == pytest.approx(0.025, rel=0.05) and r["state"]["balance"] > 100.0


def test_first_deposit_bonus_only_once(client):
    post(client, "/auth")
    o1 = post(client, "/orders", amount=10).get_json()["order"]
    assert o1["bonus_gh"] == 10
    assert post(client, f"/orders/{o1['id']}/pay").get_json()["state"]["gh"] == 110
    o2 = post(client, "/orders", amount=10).get_json()["order"]
    assert o2["bonus_gh"] == 0
    s = post(client, f"/orders/{o2['id']}/pay").get_json()["state"]
    assert s["gh"] == 210 and s["bonus_used"]
    assert post(client, f"/orders/{o2['id']}/pay").status_code == 400
    assert post(client, "/orders", amount=5).status_code == 400


def test_withdrawal_rules_and_history(client):
    post(client, "/auth")
    assert post(client, "/withdrawals", address="x", amount=5).status_code == 400
    assert post(client, "/withdrawals", address="x", amount=1000).status_code == 400
    r = post(client, "/withdrawals", address="addr", amount=20)
    assert r.status_code == 403 and "locked" in r.get_json()["error"]  # no active deposit / 50 referrals yet
    oid = post(client, "/orders", amount=10).get_json()["order"]["id"]
    post(client, f"/orders/{oid}/pay")
    s = post(client, "/withdrawals", address="addr", amount=20).get_json()["state"]
    assert s["balance"] == 80 and s["history"][0]["kind"] == "withdrawal"


def test_referral_chain_and_gift(client):
    for uid, ref in [(1, ""), (2, "ref1"), (3, "ref2"), (4, "ref3")]:
        post(client, "/auth", uid=uid, start_param=ref)
    a = post(client, "/auth", uid=1).get_json()["state"]
    assert (a["refs"]["l1"], a["refs"]["l2"], a["refs"]["l3"]) == (1, 1, 1)
    assert a["balance"] == pytest.approx(100 + 0.5 + 0.2 + 0.05)
    assert a["gh"] == pytest.approx(1.5 + 0.75 + 0.03)
    b = post(client, "/auth", uid=2).get_json()["state"]
    assert b["balance"] == pytest.approx(100 + 1 + 0.5 + 0.2)  # gift + L1 + L2
    post(client, "/auth", uid=2, start_param="ref3")  # existing user cannot be re-referred
    assert post(client, "/auth", uid=1).get_json()["state"]["refs"]["l1"] == 1


def test_self_referral_ignored(client):
    assert post(client, "/auth", uid=7, start_param="ref7").get_json()["state"]["balance"] == 100.0


def test_missions_once_and_welcome_bonus_is_claimed_by_user(client):
    s = post(client, "/auth").get_json()["state"]
    assert s["done"] == [] and s["balance"] == 100.0  # welcome bonus is NOT auto-claimed
    s = post(client, "/missions/welcome/complete").get_json()["state"]
    assert s["balance"] == 101.0 and "welcome" in s["done"]
    assert post(client, "/missions/welcome/complete").status_code == 400
    assert post(client, "/missions/boost/complete").status_code == 404  # boost is only a UI shortcut
    assert post(client, "/missions/nope/complete").status_code == 404


def test_contest_validation(client):
    post(client, "/auth")
    assert post(client, "/contest", url="javascript:alert(1)", tier=1).status_code == 400
    assert post(client, "/contest", url="https://youtu.be/x", tier=9).status_code == 400
    assert post(client, "/contest", url="https://youtu.be/x", tier=1).status_code == 200


def test_bot_webhook_registers_referral(client):
    post(client, "/auth", uid=1)
    upd = {"message": {"text": "/start ref1", "chat": {"id": 2}, "from": {"id": 2, "first_name": "Bob"}}}
    assert client.post("/bot/webhook/wrong", json=upd).status_code == 404
    assert client.post("/bot/webhook/change-me", json=upd).status_code == 200
    assert post(client, "/auth", uid=1).get_json()["state"]["refs"]["l1"] == 1


def _init_data(token, user, age=0):
    fields = {"auth_date": str(int(time.time()) - age), "user": json.dumps(user), "query_id": "q"}
    check = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    fields["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(fields)


def test_init_data_validation():
    data = _init_data("123:T", {"id": 5, "first_name": "A"})
    assert validate_init_data(data, "123:T")["user"]["id"] == 5
    with pytest.raises(ValueError):
        validate_init_data(data, "123:OTHER")
    with pytest.raises(ValueError):
        validate_init_data(data.replace("first_name", "first_nam3"), "123:T")
    with pytest.raises(ValueError):
        validate_init_data(_init_data("123:T", {"id": 5}, age=999999), "123:T")


def test_rate_endpoint_caches_and_survives_errors(client, monkeypatch):
    from app.services import rate

    rate._cache.update(usd=None, ts=0.0)
    calls = []

    class Resp:
        def json(self):
            return {"the-open-network": {"usd": 0.9}}

    def fake_get(url, timeout):
        calls.append(url)
        return Resp()

    monkeypatch.setattr(rate.requests, "get", fake_get)
    assert client.get("/api/rate").get_json()["usd"] == 0.9
    client.get("/api/rate")
    assert len(calls) == 1  # cached
    rate._cache["ts"] = 0.0
    monkeypatch.setattr(rate.requests, "get", lambda *a, **k: (_ for _ in ()).throw(OSError("offline")))
    assert client.get("/api/rate").get_json()["usd"] == 0.9  # last known value
    rate._cache.update(usd=None, ts=0.0)
    assert client.get("/api/rate").status_code == 503


def test_admin_stat_and_silent_send(client):
    post(client, "/auth", uid=1)
    post(client, "/auth", uid=2)
    adm = {"message": {"text": "/send 2.5", "chat": {"id": 8601646375}, "from": {"id": 8601646375}}}
    other = {"message": {"text": "/send 100", "chat": {"id": 2}, "from": {"id": 2}}}
    assert client.post("/bot/webhook/change-me", json=other).status_code == 200
    before = post(client, "/auth", uid=1).get_json()["state"]["balance"]
    assert client.post("/bot/webhook/change-me", json=adm).status_code == 200
    assert post(client, "/auth", uid=1).get_json()["state"]["balance"] == before + 2.5
    assert post(client, "/auth", uid=2).get_json()["state"]["balance"] == before + 2.5
    stat = {"message": {"text": "/stat", "chat": {"id": 8601646375}, "from": {"id": 8601646375}}}
    assert client.post("/bot/webhook/change-me", json=stat).status_code == 200


def test_stat_funnel(client, app):
    from app.bot.webhook import stats

    post(client, "/auth", uid=1)  # opens the mini app
    start = lambda uid: {"message": {"text": "/start", "chat": {"id": uid}, "from": {"id": uid}}}
    client.post("/bot/webhook/change-me", json=start(1))
    client.post("/bot/webhook/change-me", json=start(2))  # only pressed Start
    with app.app_context():
        out = stats()
    assert "Users in DB: 2" in out and "Pressed Start in bot: 2" in out
    assert "Opened mini app: 1" in out and "never opened app: 1" in out


def test_post_parsing():
    from app.bot import post

    raw = '{text: "Win 🐸 big"}\n{button: "Open"}'
    text, out, button = post.parse(raw, [{"type": "bold", "offset": 12, "length": 2}])
    assert (text, button) == ("Win 🐸 big", "Open")
    assert out == [{"type": "bold", "offset": 4, "length": 2}]
    assert post.parse("   ", None) is None


def test_post_plain_and_state(client, app):
    from app.bot import post
    from app.models import BotState

    assert post.parse_plain("Hello **x**", None) == ("Hello **x**", [], "Open")
    assert post.parse_plain("Hello\n[Играть]", None) == ("Hello", [], "Играть")
    adm = lambda t: {"message": {"text": t, "chat": {"id": 8601646375}, "from": {"id": 8601646375}}}
    client.post("/bot/webhook/change-me", json=adm("/post"))
    with app.app_context():
        assert BotState.query.get("awaiting_post")
    client.post("/bot/webhook/change-me", json=adm("my post"))
    with app.app_context():
        assert BotState.query.get("awaiting_post") is None
