import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Find backend folder dynamically
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

TEMPLATE_PATH = os.path.join(BASE_DIR, "templates", "email_templates.txt")


def load_template():
    """
    Reads the email template file
    """
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        template = f.read()

    return template


def generate_email(data):
    """
    Generates the final email by replacing placeholders
    """

    template = load_template()

    email = template
    email = email.replace("{name}", data["name"])
    email = email.replace("{role}", data["role"])
    email = email.replace("{email}", data["email"])
    email = email.replace("{total}", str(data["total"]))
    email = email.replace("{completed}", str(data["completed"]))
    email = email.replace("{pending}", str(data["pending"]))
    email = email.replace("{ticket}", data["ticket"])
    email = email.replace("{time}", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    return email


def send_email(to_email: str, subject: str, email_text: str):
    """
    Sends the email using SMTP. Falls back to console print if SMTP is not configured.
    """
    smtp_server = os.environ.get("SMTP_SERVER")
    smtp_port = os.environ.get("SMTP_PORT", 587)
    smtp_username = os.environ.get("SMTP_USERNAME")
    smtp_password = os.environ.get("SMTP_PASSWORD")

    if not smtp_server or not smtp_username or not smtp_password:
        print(f"\n[MOCK EMAIL SEND] To: {to_email} | Subject: {subject}")
        print("-" * 40)
        print(email_text)
        print("-" * 40)
        print("Set SMTP_SERVER, SMTP_USERNAME, SMTP_PASSWORD to send real emails.")

        # Keep saving to file for testing purposes if SMTP is not configured
        save_dir = os.path.join(BASE_DIR, "sent_emails")
        os.makedirs(save_dir, exist_ok=True)
        file_path = os.path.join(save_dir, "onboarding_email.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"To: {to_email}\nSubject: {subject}\n\n{email_text}")
        print("Mock email saved to:", file_path)
        return

    try:
        msg = MIMEMultipart()
        msg['From'] = smtp_username
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(email_text, 'plain', 'utf-8'))

        server = smtplib.SMTP(smtp_server, int(smtp_port))
        server.starttls()
        server.login(smtp_username, smtp_password)
        text = msg.as_string()
        server.sendmail(smtp_username, to_email, text)
        server.quit()
        print(f"Successfully sent email to {to_email}")
    except Exception as e:
        print(f"Failed to send email to {to_email}: {e}")