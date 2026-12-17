"""
NutriAI - Email OTP Verification Service
Supports:
1. Gmail OAuth2 (Gmail REST API via GMAIL_CLIENT_ID / GMAIL_CLIENT_SECRET / GMAIL_REFRESH_TOKEN)
2. Standard SMTP (App Password via SMTP_HOST / SMTP_USER / SMTP_PASSWORD)
3. Local Demo fallback (OTP_MODE=auto or local_demo) when offline or unconfigured.
"""

import os
import base64
import smtplib
import logging
from email.message import EmailMessage
from typing import Dict, Any

import httpx

logger = logging.getLogger("nutriai.email")

GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GMAIL_SEND_URL   = "https://gmail.googleapis.com/gmail/v1/users/me/messages/send"


def is_smtp_configured() -> bool:
    """Return True if SMTP host and credentials are configured in environment."""
    return bool(
        os.getenv("SMTP_HOST", "").strip()
        and os.getenv("SMTP_USER", "").strip()
        and os.getenv("SMTP_PASSWORD", "").strip()
    )


def is_gmail_oauth_configured() -> bool:
    """Return True if Gmail OAuth2 client credentials and refresh token are configured."""
    return bool(
        os.getenv("GMAIL_CLIENT_ID", "").strip()
        and os.getenv("GMAIL_CLIENT_SECRET", "").strip()
        and os.getenv("GMAIL_REFRESH_TOKEN", "").strip()
    )


def is_email_configured() -> bool:
    """Return True if any real email delivery method (Gmail OAuth2 or SMTP) is configured."""
    return is_gmail_oauth_configured() or is_smtp_configured()


def get_email_transport() -> str:
    """Return the active email transport name based on OTP_MODE and credentials."""
    otp_mode = os.getenv("OTP_MODE", "auto").strip().lower()
    if otp_mode == "local_demo":
        return "local_demo"
    if otp_mode == "gmail_oauth" and is_gmail_oauth_configured():
        return "gmail_oauth"
    if otp_mode == "smtp" and is_smtp_configured():
        return "smtp"
    if is_gmail_oauth_configured():
        return "gmail_oauth"
    if is_smtp_configured():
        return "smtp"
    return "local_demo"


def _build_otp_message(to_email: str, username: str, otp_code: str, sender: str) -> EmailMessage:
    msg = EmailMessage()
    msg["Subject"] = f"NutriAI Verification Code: {otp_code}"
    if sender:
        msg["From"] = sender
    msg["To"] = to_email

    plain_body = (
        f"Hello {username},\n\n"
        f"Your NutriAI email verification code is: {otp_code}\n"
        f"This code is valid for 10 minutes.\n\n"
        f"مرحباً {username}،\n"
        f"رمز التحقق الخاص بحسابك في NutriAI هو: {otp_code}\n"
        f"الرمز صالح لمدة 10 دقائق.\n"
    )
    html_body = f"""
    <div style="font-family:Segoe UI,Arial,sans-serif;max-width:520px;margin:auto;padding:24px;border:1px solid #e2e8f0;border-radius:12px;">
      <h2 style="color:#16a34a;margin-top:0;">🥗 NutriAI — Email Verification</h2>
      <p>Hello <strong>{username}</strong>,</p>
      <p>Use the verification code below to activate your NutriAI account:</p>
      <div style="font-size:28px;font-weight:700;letter-spacing:6px;text-align:center;padding:16px;background:#f0fdf4;color:#15803d;border-radius:8px;margin:16px 0;">
        {otp_code}
      </div>
      <p style="color:#64748b;font-size:13px;">Valid for 10 minutes.</p>
      <hr style="border:none;border-top:1px solid #e2e8f0;margin:20px 0;">
      <p dir="rtl" style="text-align:right;">مرحباً <strong>{username}</strong>، رمز التفعيل الخاص بك في <strong>NutriAI</strong> هو <strong>{otp_code}</strong> (صالح لمدة 10 دقائق).</p>
    </div>
    """
    msg.set_content(plain_body)
    msg.add_alternative(html_body, subtype="html")
    return msg


def _send_via_gmail_oauth(msg: EmailMessage) -> None:
    """Exchange Google refresh_token for an access_token and send via Gmail REST API."""
    client_id     = os.getenv("GMAIL_CLIENT_ID", "").strip()
    client_secret = os.getenv("GMAIL_CLIENT_SECRET", "").strip()
    refresh_token = os.getenv("GMAIL_REFRESH_TOKEN", "").strip()

    with httpx.Client(timeout=15.0) as client:
        token_resp = client.post(
            GOOGLE_TOKEN_URL,
            data={
                "client_id":     client_id,
                "client_secret": client_secret,
                "refresh_token": refresh_token,
                "grant_type":    "refresh_token",
            },
        )
        token_resp.raise_for_status()
        access_token = token_resp.json().get("access_token")
        if not access_token:
            raise RuntimeError("Google OAuth2 response did not contain an access_token")

        raw_message = base64.urlsafe_b64encode(msg.as_bytes()).decode("ascii")
        send_resp = client.post(
            GMAIL_SEND_URL,
            headers={"Authorization": f"Bearer {access_token}"},
            json={"raw": raw_message},
        )
        send_resp.raise_for_status()


def _send_via_smtp(msg: EmailMessage) -> None:
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASSWORD", "").replace(" ", "").strip()

    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=12) as server:
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
    else:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=12) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)


def send_otp_email(to_email: str, username: str, otp_code: str) -> Dict[str, Any]:
    """
    Send a 6-digit verification code to `to_email`.
    Returns delivery metadata: {"sent": bool, "mode": "gmail_oauth" | "smtp" | "local_demo", "error": Optional[str]}.
    """
    transport = get_email_transport()
    if transport == "local_demo":
        logger.info(
            "Local demo OTP for user '%s' (%s): %s",
            username,
            to_email,
            otp_code,
        )
        return {"sent": False, "mode": "local_demo", "error": None}

    sender = (
        os.getenv("SMTP_FROM", "").strip()
        or os.getenv("SMTP_USER", "").strip()
        or "me"
    )
    msg = _build_otp_message(to_email, username, otp_code, sender=sender)

    try:
        if transport == "gmail_oauth":
            _send_via_gmail_oauth(msg)
            logger.info("Verification OTP email sent via Gmail OAuth2 to %s", to_email)
            return {"sent": True, "mode": "gmail_oauth", "error": None}

        _send_via_smtp(msg)
        logger.info("Verification OTP email sent via SMTP to %s", to_email)
        return {"sent": True, "mode": "smtp", "error": None}
    except Exception as exc:
        logger.warning("%s delivery failed (%s); falling back to local_demo mode", transport, exc)
        return {"sent": False, "mode": "local_demo", "error": str(exc)}
