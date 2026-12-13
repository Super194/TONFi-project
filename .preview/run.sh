#!/bin/bash
# local preview: flask :5000 + caddy :8080 (static front + /api proxy)
cd /app/backend && set -a && . ./.env && set +a
setsid -f .venv/bin/gunicorn -b 127.0.0.1:5000 wsgi:app >/var/log/backend.log 2>&1
sed 's#window.TONFI_API = "[^"]*"#window.TONFI_API = window.location.origin;window.TONFI_DEV_USER="1"#' /app/backend/app/static/index.html > /tmp/site/index.html
setsid -f caddy run --config /app/.preview/Caddyfile >/var/log/caddy.log 2>&1
