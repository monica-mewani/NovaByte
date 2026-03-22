import json
import requests
import time

# Wait for server to start
time.sleep(2)

BASE_URL = "http://127.0.0.1:8000"

# Test 1: Register a new user
print("=" * 50)
print("TEST 1: Register a new user")
print("=" * 50)

register_data = {
    "username": "alice_johnson",
    "email": "alice@example.com",
    "full_name": "Alice Johnson",
    "password": "securepassword123"
}

try:
    response = requests.post(
        f"{BASE_URL}/api/auth/register",
        json=register_data,
        timeout=5
    )
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Login with the registered user
print("\n" + "=" * 50)
print("TEST 2: Login with registered user")
print("=" * 50)

login_data = {
    "username": "alice@example.com",
    "password": "securepassword123"
}

try:
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data=login_data,  # OAuth2 requires form data, not JSON
        timeout=5
    )
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    if response.status_code == 200:
        token = response.json().get("access_token")
        print(f"\n✓ Login successful! Token: {token[:20]}...")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Get current user info (requires token)
print("\n" + "=" * 50)
print("TEST 3: Get current user info")
print("=" * 50)

try:
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/api/auth/me",
        headers=headers,
        timeout=5
    )
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 50)
print("All tests completed!")
print("=" * 50)
