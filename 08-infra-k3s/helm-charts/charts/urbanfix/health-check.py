#!/usr/bin/env python3
"""UrbanFix remote health-check + Telegram alert.

Checks the public UrbanFix endpoint(s) over HTTPS and sends a Telegram
alert only when the site is down (non-200) — not when it recovers,
to keep noise low. State is persisted in a small json file so we don't
spamming alerts on every 30s poll.

Run via cron or the k8s CronJob. Exit code: 0 = reachable (or recovered),
1 = down (alert sent).
"""
import json
import os
import sys
import time
from urllib import request
from urllib.error import URLError, HTTPError

BASE_URL = os.environ.get("URBANFIX_BASE_URL", "https://urbanfix.aldof.duckdns.org")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
STATE_FILE = os.environ.get("HC_STATE_FILE", "/tmp/urbanfix-health.json")
ALERT_COOLDOWN = int(os.environ.get("ALERT_COOLDOWN_SECONDS", "3600"))  # 1h min between alerts

TIMEOUT = 15


def check_url(url: str):
    req = request.Request(url, method="GET", headers={"User-Agent": "urbanfix-healthcheck/1.0"})
    with request.urlopen(req, timeout=TIMEOUT) as resp:
        return resp.status, resp.read(512)


def load_state() -> dict:
    try:
        with open(STATE_FILE) as fh:
            return json.load(fh)
    except (FileNotFoundError, ValueError):
        return {}


def save_state(st: dict):
    try:
        with open(STATE_FILE, "w") as fh:
            json.dump(st, fh)
    except OSError as exc:
        print(f"WARN: could not save state: {exc}", file=sys.stderr)


def send_telegram(msg: str):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("WARN: TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID unset, skipping Telegram", file=sys.stderr)
        return
    payload = json.dumps({"chat_id": TELEGRAM_CHAT_ID, "text": msg}).encode()
    req = request.Request(
        f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with request.urlopen(req, timeout=15) as resp:
            print(f"telegram: HTTP {resp.status}")
    except (URLError, HTTPError) as exc:
        print(f"WARN: telegram send failed: {exc}", file=sys.stderr)


def main() -> int:
    st = load_state()
    now = time.time()
    try:
        status, _ = check_url(BASE_URL)
    except (URLError, HTTPError, OSError, ValueError) as exc:
        status = None
        error = str(exc)
    else:
        error = ""

    healthy = status == 200

    if healthy:
        was_down = st.get("down", False)
        st["down"] = False
        st["last_ok"] = now
        save_state(st)
        if was_down:
            send_telegram(f"UrbanFix RECOVERED: {BASE_URL} is back up (HTTP {status}).")
        print(f"OK {BASE_URL} -> HTTP {status}")
        return 0

    # Unhealthy path
    reason = f"HTTP {status}" if status else error
    last_alert = st.get("last_alert_ts", 0)
    cooled = now - last_alert >= ALERT_COOLDOWN
    if not st.get("down", False) or cooled:
        st["down"] = True
        if cooled:
            st["last_alert_ts"] = now
        save_state(st)
        send_telegram(
            f"UrbanFix DOWN: {BASE_URL} unreachable ({reason})."
            f" Host: {os.environ.get('HOSTNAME', 'unknown')}"
        )
    print(f"DOWN {BASE_URL} -> {reason}")
    return 1


if __name__ == "__main__":
    sys.exit(main())