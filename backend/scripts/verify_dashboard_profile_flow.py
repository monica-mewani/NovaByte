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
    email = f"dashprof_{stamp}@example.com"
    username = f"dashprof_{stamp}"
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

    profile = requests.get(f"{BASE_URL}/api/profile", headers=headers, timeout=20)
    profile.raise_for_status()
    pdata = profile.json()
    print("profile_name", pdata.get("name"))

    options = requests.get(f"{BASE_URL}/api/profile/options", headers=headers, timeout=20)
    options.raise_for_status()
    odata = options.json()
    print("options_roles", len(odata.get("roles", [])))

    analytics = requests.get(f"{BASE_URL}/api/dashboard/analytics", headers=headers, timeout=20)
    analytics.raise_for_status()
    adata = analytics.json()
    print("analytics_keys", sorted(list(adata.keys()))[:6])
    print("insights_count", len(adata.get("insights", [])))
    print("phase_count", len(adata.get("phaseBreakdown", [])))

    assert "insights" in adata
    assert "phaseBreakdown" in adata
    assert len(odata.get("roles", [])) > 0

    print("ok")


if __name__ == "__main__":
    main()
