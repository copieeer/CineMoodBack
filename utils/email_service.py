import os
import aiosmtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")

async def send_verification_email(email: str, code: str):
    msg = MIMEText(f"Ваш код подтверждения: {code}")
    msg["Subject"] = "Код подтверждения"
    msg["From"] = SMTP_USER
    msg["To"] = email

    await aiosmtplib.send(
        msg, hostname=SMTP_HOST, port=SMTP_PORT, start_tls=True,
        username=SMTP_USER, password=SMTP_PASS
    )
