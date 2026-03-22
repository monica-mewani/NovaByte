import time
import requests

BASE_URL = "http://127.0.0.1:8000"


def wait_for_backend():
    for _ in range(50):
        try:
            if requests.get(f"{BASE_URL}/openapi.json", timeout=2).status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.3)
    return False


def stream_until_done(url: str, headers: dict, payload: dict):
    resp = requests.post(url, json=payload, headers=headers, stream=True, timeout=120)
    resp.raise_for_status()
    for line in resp.iter_lines(decode_unicode=True):
        if line and line.startswith("data: "):
            if "checklist_generated" in line or "checklist_updated" in line or '"done"' in line:
                print(line[:240])
            if '"done"' in line:
                break


def main():
    if not wait_for_backend():
        raise SystemExit("backend not ready")

    stamp = int(time.time())
    email = f"checkfix_{stamp}@example.com"
    username = f"checkfix_{stamp}"
    password = "TestPassword123"

    requests.post(
        f"{BASE_URL}/api/auth/register",
        json={"username": username, "email": email, "password": password},
        timeout=30,
    )

    login = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={"username": email, "password": password},
        timeout=30,
    )
    login.raise_for_status()
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    sid = requests.post(
        f"{BASE_URL}/api/sessions",
        json={},
        headers=headers,
        timeout=60,
    ).json()["session_id"]
    print("session", sid)

    stream_until_done(
        f"{BASE_URL}/api/sessions/{sid}/chat/stream",
        headers,
        {"content": "I am a backend intern using node.js"},
    )

    checklist = requests.get(
        f"{BASE_URL}/api/sessions/{sid}/checklist",
        headers=headers,
        timeout=30,
    ).json()["checklist"]
    print("checklist_count", len(checklist))
    if not checklist:
        raise SystemExit("checklist not generated")

    first_id = checklist[0]["id"]
    first_status = next(i["status"] for i in checklist if i["id"] == first_id)
    print("first_before", first_id, first_status)

    stream_until_done(
        f"{BASE_URL}/api/sessions/{sid}/chat/stream",
        headers,
        {"content": f"I completed {first_id}. mark it completed."},
    )

    updated = requests.get(
        f"{BASE_URL}/api/sessions/{sid}/checklist",
        headers=headers,
        timeout=30,
    ).json()["checklist"]
    status = next((i["status"] for i in updated if i["id"] == first_id), None)
    print("first_after", first_id, status)

    if status != "Completed":
        raise SystemExit("checklist item not updated")

    print("ok")


if __name__ == "__main__":
    main()
