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
    email = f"kbverify_{stamp}@example.com"
    username = f"kbverify_{stamp}"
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

    articles_resp = requests.get(f"{BASE_URL}/api/knowledge/articles", headers=headers, timeout=20)
    articles_resp.raise_for_status()
    articles = articles_resp.json().get("articles", [])
    print("articles_count", len(articles))
    if not articles:
        raise SystemExit("no articles returned")

    article_id = articles[0]["id"]
    article_resp = requests.get(f"{BASE_URL}/api/knowledge/articles/{article_id}", headers=headers, timeout=20)
    article_resp.raise_for_status()
    article = article_resp.json()
    print("article_title", article.get("title", ""))

    ask_resp = requests.post(
        f"{BASE_URL}/api/knowledge/ask",
        headers=headers,
        json={"query": "How do I set up the development environment?"},
        timeout=25,
    )
    ask_resp.raise_for_status()
    ask_data = ask_resp.json()
    print("answer_len", len(ask_data.get("answer", "")))
    print("citations", len(ask_data.get("citations", [])))

    if not ask_data.get("answer"):
        raise SystemExit("no answer returned")

    print("ok")


if __name__ == "__main__":
    main()
