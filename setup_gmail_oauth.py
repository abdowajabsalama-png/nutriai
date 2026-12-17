"""
NutriAI - One-Time Gmail OAuth2 Setup Helper
Runs a temporary local callback server on http://127.0.0.1:8099/callback,
opens Google's OAuth consent screen for Gmail send permission, saves the
refresh_token into .env, and optionally sends a real verification test email.
"""

import os
import sys
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import httpx
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent
ENV_PATH = PROJECT_ROOT / ".env"

REDIRECT_URI = "http://127.0.0.1:8099/callback"
AUTH_URL     = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL    = "https://oauth2.googleapis.com/token"
SCOPE        = "https://www.googleapis.com/auth/gmail.send"


def _upsert_env(values: dict[str, str]) -> None:
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines() if ENV_PATH.exists() else []
    updated = []
    seen = set()
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in line:
            key = line.split("=", 1)[0].strip()
            if key in values:
                updated.append(f"{key}={values[key]}")
                seen.add(key)
                continue
        updated.append(line)
    for key, val in values.items():
        if key not in seen:
            updated.append(f"{key}={val}")
    ENV_PATH.write_text("\n".join(updated) + "\n", encoding="utf-8")


def main() -> int:
    load_dotenv(ENV_PATH)

    print("=" * 64)
    print("NutriAI - Gmail OAuth2 Setup (Real Email OTP Delivery)")
    print("=" * 64)
    print("Prerequisites in Google Cloud Console (console.cloud.google.com):")
    print("1. Enable 'Gmail API'.")
    print("2. Configure OAuth consent screen (External -> add your Gmail as Test user).")
    print("3. Create OAuth Client ID (Desktop app, or Web app with redirect URI:")
    print(f"   {REDIRECT_URI})")
    print("-" * 64)

    client_id = os.getenv("GMAIL_CLIENT_ID", "").strip()
    if not client_id:
        client_id = input("Enter GMAIL_CLIENT_ID: ").strip()
    else:
        print(f"Using GMAIL_CLIENT_ID from .env: {client_id[:16]}...")

    client_secret = os.getenv("GMAIL_CLIENT_SECRET", "").strip()
    if not client_secret:
        client_secret = input("Enter GMAIL_CLIENT_SECRET: ").strip()
    else:
        print("Using GMAIL_CLIENT_SECRET from .env.")

    if not client_id or not client_secret:
        print("ERROR: Both GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET are required.")
        return 1

    auth_code_holder = {"code": None, "error": None}

    class CallbackHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != "/callback":
                self.send_response(404)
                self.end_headers()
                return
            qs = urllib.parse.parse_qs(parsed.query)
            auth_code_holder["code"] = qs.get("code", [None])[0]
            auth_code_holder["error"] = qs.get("error", [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            if auth_code_holder["code"]:
                body = "<h2>NutriAI Gmail OAuth2 Connected!</h2><p>You can close this tab and return to the terminal.</p>"
            else:
                body = f"<h2>Authorization failed: {auth_code_holder['error']}</h2>"
            self.wfile.write(body.encode("utf-8"))

        def log_message(self, format, *args):
            return

    params = urllib.parse.urlencode(
        {
            "client_id":     client_id,
            "redirect_uri":  REDIRECT_URI,
            "response_type": "code",
            "scope":         SCOPE,
            "access_type":   "offline",
            "prompt":        "consent",
        }
    )
    consent_url = f"{AUTH_URL}?{params}"

    server = HTTPServer(("127.0.0.1", 8099), CallbackHandler)
    print("\nOpening Google OAuth consent screen in your browser...")
    print(f"If it does not open automatically, visit:\n{consent_url}\n")
    webbrowser.open(consent_url)

    server.handle_request()
    server.server_close()

    if auth_code_holder["error"] or not auth_code_holder["code"]:
        print(f"OAuth authorization failed: {auth_code_holder['error']}")
        return 1

    resp = httpx.post(
        TOKEN_URL,
        data={
            "code":          auth_code_holder["code"],
            "client_id":     client_id,
            "client_secret": client_secret,
            "redirect_uri":  REDIRECT_URI,
            "grant_type":    "authorization_code",
        },
        timeout=15.0,
    )
    if resp.status_code != 200:
        print(f"Token exchange failed ({resp.status_code}): {resp.text}")
        return 1

    token_data = resp.json()
    refresh_token = token_data.get("refresh_token", "").strip()
    if not refresh_token:
        print("Google did not return a refresh_token. Revoke previous app access and retry with prompt=consent.")
        return 1

    _upsert_env(
        {
            "GMAIL_CLIENT_ID":     client_id,
            "GMAIL_CLIENT_SECRET": client_secret,
            "GMAIL_REFRESH_TOKEN": refresh_token,
            "OTP_MODE":            "auto",
        }
    )
    print("\nSaved GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET, and GMAIL_REFRESH_TOKEN to .env!")

    test_to = input("\nSend a real test OTP email now? Enter Gmail address (or press Enter to skip): ").strip()
    if test_to:
        load_dotenv(ENV_PATH, override=True)
        sys.path.insert(0, str(PROJECT_ROOT))
        from backend.email_service import send_otp_email
        res = send_otp_email(test_to, "NutriAI_Test", "123456")
        print("Delivery result:", res)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
