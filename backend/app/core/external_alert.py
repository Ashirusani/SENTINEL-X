
import hashlib
import hmac
import json
import logging
import os
import secrets
import time
from pathlib import Path

import requests


logger = logging.getLogger("sentinelx.external_alert")

PROJECT_DIR = Path(__file__).resolve().parents[3]

SECRET_FILE = (
    PROJECT_DIR
    / "security"
    / "credentials"
    / "windows_alert_secret.txt"
)

CERTIFICATE_FILE = (
    PROJECT_DIR
    / "security"
    / "certificates"
    / "windows_receiver.pem"
)

ALERT_URL = os.getenv(
    "SENTINELX_ALERT_URL",
    "https://192.168.19.129:8443/api/v1/alerts",
)

REQUEST_TIMEOUT = 10


def send_external_alert(alert: dict) -> bool:
    """Send an HMAC-authenticated alert over verified HTTPS."""

    if not SECRET_FILE.is_file():
        raise FileNotFoundError("External alert credential file is missing")

    if not CERTIFICATE_FILE.is_file():
        raise FileNotFoundError("Windows receiver certificate is missing")

    secret = SECRET_FILE.read_text(encoding="utf-8").strip()

    if len(secret) < 40:
        raise ValueError("External alert credential is invalid")

    timestamp = str(int(time.time()))
    nonce = secrets.token_hex(16)

    body = json.dumps(
        alert,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")

    signed_data = (
        timestamp.encode("utf-8")
        + b"."
        + nonce.encode("utf-8")
        + b"."
        + body
    )

    signature = hmac.new(
        secret.encode("utf-8"),
        signed_data,
        hashlib.sha256,
    ).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-SENTINEL-Timestamp": timestamp,
        "X-SENTINEL-Nonce": nonce,
        "X-SENTINEL-Signature": signature,
    }

    response = requests.post(
        ALERT_URL,
        data=body,
        headers=headers,
        verify=str(CERTIFICATE_FILE),
        timeout=REQUEST_TIMEOUT,
        allow_redirects=False,
    )

    response.raise_for_status()

    result = response.json()

    if result.get("status") != "received":
        raise RuntimeError("Windows receiver did not confirm alert storage")

    logger.info("External security alert delivered successfully")

    return True
