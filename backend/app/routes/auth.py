from datetime import datetime, timedelta
import hashlib
import secrets
import smtplib
from email.mime.text import MIMEText
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import UserDB, PasswordResetTokenDB
from app.auth.utils import get_password_hash, verify_password, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
from app.config import settings
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["auth"])

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _send_password_reset_email(recipient: str, reset_link: str):
    subject = "NovaByte Password Reset"
    body = (
        "We received a request to reset your NovaByte account password.\n\n"
        f"Reset link: {reset_link}\n\n"
        f"This link will expire in {settings.PASSWORD_RESET_EXPIRE_MINUTES} minutes.\n"
        "If you did not request this, you can ignore this email."
    )

    if settings.EMAIL_MODE == "mock":
        out_dir = settings.BASE_DIR / "sent_emails"
        out_dir.mkdir(parents=True, exist_ok=True)
        filename = out_dir / f"password_reset_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.txt"
        filename.write_text(f"To: {recipient}\nSubject: {subject}\n\n{body}", encoding="utf-8")
        return

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = settings.SMTP_USER
    msg["To"] = recipient

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=20) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.sendmail(settings.SMTP_USER, [recipient], msg.as_string())

@router.post("/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    print(f"Register endpoint hit: {user_data}")
    db_user = db.query(UserDB).filter(
        (UserDB.username == user_data.username) | (UserDB.email == user_data.email)
    ).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username or email already registered")
    
    hashed_password = get_password_hash(user_data.password)
    new_user = UserDB(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Allow login with either username or email
    user = db.query(UserDB).filter(
        (UserDB.username == form_data.username) | (UserDB.email == form_data.username)
    ).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
def read_users_me(current_user: UserDB = Depends(get_current_user)):
    return current_user


@router.post("/logout")
def logout(current_user: UserDB = Depends(get_current_user)):
    # JWTs are stateless in this app; client-side token removal completes sign-out.
    return {"message": f"User {current_user.username} signed out successfully"}


@router.post("/forgot-password/request")
def forgot_password_request(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    # Always return success to avoid disclosing whether an email is registered.
    response = {"message": "If this email exists, a password reset link has been sent."}

    user = db.query(UserDB).filter(UserDB.email == payload.email).first()
    if not user:
        return response

    now = datetime.utcnow()
    db.query(PasswordResetTokenDB).filter(
        PasswordResetTokenDB.user_id == user.id,
        PasswordResetTokenDB.used_at.is_(None),
    ).update({"used_at": now}, synchronize_session=False)

    raw_token = secrets.token_urlsafe(32)
    token_hash = _hash_token(raw_token)
    expires_at = now + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES)

    db.add(
        PasswordResetTokenDB(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
    )
    db.commit()

    reset_link = f"{settings.FRONTEND_BASE_URL.rstrip('/')}/reset-password?token={raw_token}"
    try:
        _send_password_reset_email(user.email, reset_link)
    except Exception as exc:
        # Do not leak delivery failures to clients and preserve the uniform response.
        print(f"Password reset email delivery failed for {user.email}: {exc}")

    return response


@router.post("/forgot-password/reset")
def forgot_password_reset(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    if len(payload.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    now = datetime.utcnow()
    token_hash = _hash_token(payload.token)

    token_row = db.query(PasswordResetTokenDB).filter(
        PasswordResetTokenDB.token_hash == token_hash,
        PasswordResetTokenDB.used_at.is_(None),
    ).first()

    if not token_row or token_row.expires_at < now:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")

    user = db.query(UserDB).filter(UserDB.id == token_row.user_id).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid reset token")

    user.password_hash = get_password_hash(payload.new_password)
    token_row.used_at = now

    db.query(PasswordResetTokenDB).filter(
        PasswordResetTokenDB.user_id == user.id,
        PasswordResetTokenDB.used_at.is_(None),
    ).update({"used_at": now}, synchronize_session=False)

    db.commit()
    return {"message": "Password reset successful"}
