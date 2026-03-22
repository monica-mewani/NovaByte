import re
import time
from pathlib import Path

import requests

BASE_URL = "http://127.0.0.1:8000"
EMAIL_DIR = Path(__file__).resolve().parents[1] / "sent_emails"


def wait_for_backend() -> bool:
    for _ in range(40):
        try:
            if requests.get(f"{BASE_URL}/openapi.json", timeout=2).status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.3)
    return False


def extract_token_from_latest_email() -> str:
    files = sorted(EMAIL_DIR.glob("password_reset_*.txt"), key=lambda p: p.stat().st_mtime)
    if not files:
        raise RuntimeError("No password reset email file generated")

    content = files[-1].read_text(encoding="utf-8")
    match = re.search(r"token=([A-Za-z0-9_\-\.]+)", content)
    if not match:
        raise RuntimeError("No reset token found in email content")
    return match.group(1)


def main() -> None:
    if not wait_for_backend():
        raise SystemExit("backend not ready")

    stamp = int(time.time())
    email = f"fp_{stamp}@example.com"
    username = f"fp_{stamp}"
    old_password = "OldPassword123"
    new_password = "NewPassword123"

    requests.post(
        f"{BASE_URL}/api/auth/register",
        json={"username": username, "email": email, "password": old_password},
        timeout=20,
    )

    req = requests.post(
        f"{BASE_URL}/api/auth/forgot-password/request",
        json={"email": email},
        timeout=20,
    )
    req.raise_for_status()

    token = extract_token_from_latest_email()
    print("token_len", len(token))

    reset = requests.post(
        f"{BASE_URL}/api/auth/forgot-password/reset",
        json={"token": token, "new_password": new_password},
        timeout=20,
    )
    reset.raise_for_status()
    print("reset_status", reset.status_code)

    old_login = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={"username": email, "password": old_password},
        timeout=20,
    )
    print("old_login_status", old_login.status_code)

    new_login = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={"username": email, "password": new_password},
        timeout=20,
    )
    new_login.raise_for_status()
    print("new_login_status", new_login.status_code)

    print("ok")


if __name__ == "__main__":
    main()
