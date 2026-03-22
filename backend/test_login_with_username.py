import json
import requests
import time

# Wait for server to start
time.sleep(2)

BASE_URL = "http://127.0.0.1:8000"

# Test: Login with correct username (not email)
print("=" * 50)
print("TEST: Login with username instead of email")
print("=" * 50)

login_data = {
    "username": "alice_johnson",  # Use username, not email
    "password": "securepassword123"
}

try:
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data=login_data,
        timeout=5
    )
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    if response.status_code == 200:
        token = response.json().get("access_token")
        print(f"\n✓ Login successful! Token: {token[:20]}...")
        
        # Test getting user info with token
        print("\n" + "=" * 50)
        print("TEST 2: Get current user info")
        print("=" * 50)
        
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
print("Test completed!")
print("=" * 50)
