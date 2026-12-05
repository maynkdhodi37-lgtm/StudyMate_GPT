import os
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

def send_otp_email(recipient: str, otp: str):
    sender = os.getenv("EMAIL_USER")
    app_password = os.getenv("EMAIL_APP_PASSWORD")

    if not sender or not app_password:
        raise RuntimeError(
            "EMAIL_USER and EMAIL_APP_PASSWORD are missing from .env"
        )

    msg = MIMEText(
        f"Your StudyMate_GPT verification code is {otp}. "
        "It expires in 5 minutes."
    )
    msg["Subject"] = "StudyMate_GPT Email Verification"
    msg["From"] = sender
    msg["To"] = recipient

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
        server.starttls()
        server.login(sender, app_password)
        server.sendmail(sender, recipient, msg.as_string())
