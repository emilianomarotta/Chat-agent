import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from core.config import settings

logger = logging.getLogger(__name__)

def get_gmail_config():
    """Get Gmail configuration from settings."""
    mail_sender = settings.mail_sender
    mail_app_password = settings.mail_app_password
    mail_receiver = settings.mail_receiver
    mail_server = settings.mail_server
    mail_port = settings.mail_port
    if not (mail_sender and mail_app_password and mail_receiver and mail_server and mail_port):
        return None
    return {
        "sender": mail_sender,
        "app_password": mail_app_password,
        "receiver": mail_receiver,
        "server": mail_server,
        "port": mail_port,
    }

def build_contact_email(user_name, user_email, user_phone, reason, sender, receiver):
    """Build the contact request email message."""
    subject = "New Contact Request from Website/User"
    body = f"""
    You have received a new contact request from a user.

    Name: {user_name}
    Email: {user_email or 'Not provided'}
    Phone: {user_phone or 'Not provided'}
    Reason for contact: {reason or 'Not provided'}
    """
    msg = MIMEMultipart()
    msg['From'] = sender
    msg['To'] = receiver
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))
    return msg

def send_email(msg, config):
    """Send the email using the appropriate SMTP method based on port."""
    try:
        if str(config['port']) == '465':
            with smtplib.SMTP_SSL(config['server'], config['port']) as server:
                server.login(config['sender'], config['app_password'])
                server.sendmail(config['sender'], config['receiver'], msg.as_string())
        else:
            with smtplib.SMTP(config['server'], config['port']) as server:
                server.ehlo()
                server.starttls()
                server.login(config['sender'], config['app_password'])
                server.sendmail(config['sender'], config['receiver'], msg.as_string())
        return True, None
    except Exception as e:
        logger.error(f"Failed to send contact request email: {e}")
        return False, str(e)
