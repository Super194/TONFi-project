# TonFi — demo Mine-To-Earn mini app (entertainment only)

GRAM is a game currency with **no real value**. There are no real deposits, withdrawals or payouts:
the payment screen shows a placeholder address and a QR that encodes plain text, and "Simulate payment"
only changes demo numbers. Please keep the "Demo" labels in the UI and in the bot messages.

```
backend/app/static/index.html   single-file (served by the backend at /) mini app (works offline in demo mode, or talks to the backend)
backend/              Flask API + Telegram bot webhook
  app/config.py         game rules and settings (env-driven)
  app/models.py         SQLAlchemy models (users, referrals, orders, history, ...)
  app/security.py       Telegram initData (HMAC) validation
  app/services/         business logic: mining, referrals (3 levels), orders, wallet, missions
  app/api/              HTTP routes (/api/...)
  app/bot/              /start welcome message (photo + buttons) and referral registration
  tests/                pytest suite (11 tests)
```

## Run the backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # fill BOT_TOKEN, WEBHOOK_SECRET, WEBAPP_URL, ALLOWED_ORIGINS
export $(grep -v '^#' .env | xargs)
python -m pytest -q           # run the tests
gunicorn wsgi:app             # or: flask --app wsgi run
```

## Connect everything
1. Deploy the backend; it also serves the mini app at `/`. Set `WEBAPP_URL` to the backend URL (the old GitHub Pages option needs `TONFI_API` set to the backend URL in `index.html`). Backend (Render, Railway, PythonAnywhere, a VPS...).
2. If you host the front elsewhere, in `index.html` set `window.TONFI_API="https://your-backend.example.com"` (top of the file).
   Leave it empty to run the pure offline demo.
3. Create the bot in @BotFather, put the token in `BOT_TOKEN`, set `WEBAPP_URL` to the hosted front-end URL.
4. Register the webhook: `flask --app wsgi set-webhook https://your-backend.example.com`.
5. `/start` sends the banner (`app/static/welcome.jpg`), text and the *Start App* / *Information* buttons.

## Referrals
Invite link: `https://t.me/TONFiMiner_bot?start=ref<telegram_id>` (bot username in `BOT_USERNAME`).
New user via a link: +1 GRAM and +2 GH/s. Referrer by level (GRAM / GH/s):
L1 0.5 / 1.5, L2 0.2 / 0.75, L3 0.05 / 0.03 (change in `app/config.py`).
The first-deposit bonus (+10% power) is granted once per user.

## API (all need `X-Telegram-Init-Data`; `X-Dev-User: <id>` works only with `DEV_AUTH=1`)
`POST /api/auth`, `GET /api/state`, `POST /api/mining/start`, `POST /api/mining/claim`,
`POST /api/orders`, `POST /api/orders/<id>/pay` (demo, off unless `ALLOW_DEMO_PAYMENTS=1`), `POST /api/withdrawals` (demo),
`GET /api/rate` (public, GRAM→USD, cached 60 s), `POST /api/missions/<key>/complete`, `POST /api/contest`, `POST /bot/webhook/<secret>`.
