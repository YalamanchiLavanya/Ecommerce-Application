import os
import requests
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
    """Send OTP using Brevo HTTPS API."""

    api_key = os.getenv("BREVO_API_KEY")
    sender_email = os.getenv("EMAIL_FROM")

    if not api_key or not sender_email:
        raise RuntimeError("Brevo API configuration is missing")

    url = "https://api.brevo.com/v3/smtp/email"

    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json"
    }

    payload = {
        "sender": {
            "name": "NovaCart",
            "email": sender_email
        },
        "to": [
            {"email": email}
        ],
        "subject": "Verify your NovaCart registration",
        "textContent": (
            f"Your NovaCart verification OTP is {otp}. "
            "It expires in 10 minutes."
        )
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=20
    )

    if response.status_code not in (200, 201, 202):
        raise RuntimeError(
            f"Brevo email error: {response.status_code} "
            f"{response.text}"
        )

    return response.json()
