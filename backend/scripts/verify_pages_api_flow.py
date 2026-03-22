import time
import requests

BASE = "http://127.0.0.1:8000"


def wait_backend():
    for _ in range(40):
        try:
            if requests.get(f"{BASE}/openapi.json", timeout=2).status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.3)
    return False


def main():
    if not wait_backend():
        raise SystemExit("backend not ready")

    stamp = int(time.time())
    email = f"pages_{stamp}@example.com"
    username = f"pages_{stamp}"
    password = "TestPassword123"

    requests.post(
        f"{BASE}/api/auth/register",
        json={"username": username, "email": email, "password": password},
        timeout=20,
    )

    login = requests.post(
        f"{BASE}/api/auth/login",
        data={"username": email, "password": password},
        timeout=20,
    )
    login.raise_for_status()
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    profile = requests.get(f"{BASE}/api/profile", headers=headers, timeout=20)
    profile.raise_for_status()
    print("profile_name", profile.json().get("name"))

    update_profile = requests.put(
        f"{BASE}/api/profile",
        headers=headers,
        json={
            "name": "Harshal",
            "email": email,
            "role": "Backend",
            "skills": ["Python", "FastAPI"],
            "programming_languages": ["Python"],
            "tech_stack": ["FastAPI", "PostgreSQL"],
            "years_of_experience": 1,
            "current_projects": "Onboarding platform",
            "past_experience": "Internship",
            "github_username": "harshal",
            "preferred_tools": ["VS Code"],
            "timezone": "Asia/Kolkata",
        },
        timeout=20,
    )
    update_profile.raise_for_status()

    analytics = requests.get(f"{BASE}/api/dashboard/analytics", headers=headers, timeout=20)
    analytics.raise_for_status()
    print("analytics_keys", sorted(list(analytics.json().keys())))

    timeline = requests.get(f"{BASE}/api/dashboard/timeline", headers=headers, timeout=20)
    timeline.raise_for_status()
    print("timeline_events", len(timeline.json().get("events", [])))

    roadmap = requests.get(f"{BASE}/api/dashboard/roadmap", headers=headers, timeout=20)
    roadmap.raise_for_status()
    print("roadmap_steps", len(roadmap.json().get("steps", [])))

    integrations = requests.get(f"{BASE}/api/dashboard/integrations", headers=headers, timeout=20)
    integrations.raise_for_status()
    print("integrations_count", len(integrations.json().get("integrations", [])))

    connect = requests.post(f"{BASE}/api/dashboard/integrations/github/connect", headers=headers, timeout=20)
    connect.raise_for_status()

    sync = requests.post(f"{BASE}/api/dashboard/integrations/sync", headers=headers, timeout=20)
    sync.raise_for_status()
    print("synced", sync.json().get("synced"))

    print("ok")


if __name__ == "__main__":
    main()
