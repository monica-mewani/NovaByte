from app.services.email_generator import generate_email, send_email

data = {
    "name": "Vanshika Wadhwani",
    "role": "Backend Intern",
    "email": "vanshika@email.com",
    "total": 30,
    "completed": 29,
    "pending": 1,
    "ticket": "FLOW-INTERN-001"
}

email_text = generate_email(data)

print(email_text)

# This will mock send (print to console) if SMTP environment variables are not set
send_email(to_email="test@example.com", subject="Test Onboarding", email_text=email_text)