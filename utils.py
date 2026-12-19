import os
import smtplib
from email.message import EmailMessage
import secrets
import hmac

#This expression generates a cryptogrphicalluy secure 
#6 digit random numeric string with leading zeros if the
#number is smaller than 100,000
def generate_otp():
    return f'{secrets.randbelow(1_000_000):06d}' 
#in above case randbelow is generating 42 --> output becomes
#000042

def otp_hash(user_id,code):
    secret = os.getenv("OTP_SECRET")
    if not secret:
        raise RuntimeError("Set OTP_SECRET in .env")
    message = f"{user_id}:{code}".encode("utf-8")
    return hmac.new(secret.encode("utf-8"),message,
                    "sha256").hexdigest()


def send_verification_email(email, otp):
    """Send OTP email using Gmail SMTP SSL."""

    sender = os.getenv("SMTP_USER", "").strip()
    password = os.getenv("SMTP_PASSWORD", "").strip()
    host = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    port = int(os.getenv("SMTP_PORT", "465"))

    if not sender or not password:
        raise RuntimeError("SMTP credentials are missing")

    message = EmailMessage()
    message["From"] = sender
    message["To"] = email
    message["Subject"] = "Verify your NovaCart registration"

    message.set_content(
        f"""
Hello,

Your NovaCart verification OTP is: {otp}

This OTP expires in 10 minutes.

Thank you,
NovaCart Team
"""
    )

    try:
        with smtplib.SMTP_SSL(
            host,
            port,
            timeout=30
        ) as server:

            server.login(sender, password)
            server.send_message(message)

    except Exception:
        import logging
        logging.exception("SMTP EMAIL DELIVERY ERROR")
        raise
