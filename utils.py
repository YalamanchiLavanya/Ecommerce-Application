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
    """Send OTP verification email using Gmail SMTP."""

    sender = os.getenv("SMTP_USER", "").strip()
    password = os.getenv("SMTP_PASSWORD", "").strip()
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587").strip())

    if not sender or not password:
        raise RuntimeError(
            "SMTP_USER or SMTP_PASSWORD is missing."
        )

    message = EmailMessage()
    message["From"] = sender
    message["To"] = email
    message["Subject"] = "Verify your NovaCart registration"

    message.set_content(
        f"""
Hello,

Thank you for registering with NovaCart.

Your OTP verification code is: {otp}

This code expires in 10 minutes.

If you did not request this code, please ignore this email.

Regards,
NovaCart Team
"""
    )

    try:
        if smtp_port == 465:
            with smtplib.SMTP_SSL(
                smtp_host, smtp_port, timeout=20
            ) as server:
                server.login(sender, password)
                server.send_message(message)

        else:
            with smtplib.SMTP(
                smtp_host, smtp_port, timeout=20
            ) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(sender, password)
                server.send_message(message)

    except Exception:
        # Log the actual error in the application logs.
        raise
