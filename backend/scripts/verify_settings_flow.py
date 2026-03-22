import time
import requests

BASE_URL = "http://127.0.0.1:8000"


def wait_for_backend() -> bool:
    for _ in range(40):
        try:
            if requests.get(f"{BASE_URL}/openapi.json", timeout=2).status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.3)
    return False


def main() -> None:
    if not wait_for_backend():
        raise SystemExit("backend not ready")

    stamp = int(time.time())
    email = f"settings_{stamp}@example.com"
    username = f"settings_{stamp}"
    password = "TestPassword123"

    requests.post(
        f"{BASE_URL}/api/auth/register",
        json={"username": username, "email": email, "password": password},
        timeout=20,
    )

    login = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={"username": email, "password": password},
        timeout=20,
    )
    login.raise_for_status()
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    get1 = requests.get(f"{BASE_URL}/api/settings", headers=headers, timeout=20)
    get1.raise_for_status()
    data1 = get1.json()
    print("default_timezone", data1.get("timezone"))

    payload = {
        "emailNotifications": False,
        "checklistReminders": False,
        "securityAlerts": True,
        "weeklyDigest": True,
        "autoStartLastSession": False,
        "compactSidebar": True,
        "timezone": "UTC",
    }

    put = requests.put(f"{BASE_URL}/api/settings", headers=headers, json=payload, timeout=20)
    put.raise_for_status()
    saved = put.json()
    print("saved_timezone", saved.get("timezone"))

    get2 = requests.get(f"{BASE_URL}/api/settings", headers=headers, timeout=20)
    get2.raise_for_status()
    data2 = get2.json()

    print("persisted_compactSidebar", data2.get("compactSidebar"))
    print("persisted_weeklyDigest", data2.get("weeklyDigest"))

    assert data2["timezone"] == "UTC"
    assert data2["compactSidebar"] is True
    assert data2["weeklyDigest"] is True

    print("ok")


if __name__ == "__main__":
    main()
