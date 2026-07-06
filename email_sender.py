import os
import smtplib
import ssl
import logging
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def send_email(subject: str, message: str):
    try:
        smtp_server = os.getenv("SMTP_SERVER")
        smtp_port = int(os.getenv("SMTP_PORT"))
        sender_email = os.getenv("EMAIL_SENDER")
        password = os.getenv("EMAIL_PASSWORD")
        receiver_email = os.getenv("EMAIL_RECEIVER")

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = sender_email
        msg["To"] = receiver_email
        msg.set_content(message)

        context = ssl.create_default_context()

        with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
            server.login(sender_email, password)
            server.send_message(msg)

        logging.info("Email notification sent successfully.")

    except Exception as err:
        logging.error(f"Email sending failed: {err}", exc_info=True)
        raise