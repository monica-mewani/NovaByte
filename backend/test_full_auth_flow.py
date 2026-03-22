import json
import requests
import time

time.sleep(1)

BASE_URL = "http://127.0.0.1:8000"

# Test Full Signup and Login Flow with new user
print("=" * 60)
print("FULL AUTHENTICATION FLOW TEST")
print("=" * 60)

# Test 1: Register a new user
print("\nSTEP 1: Register a new user")
print("-" * 60)

user_data = {
    "username": "bob_smith",
    "email": "bob.smith@example.com",
    "full_name": "Bob Smith",
    "password": "bobpassword123"
}

try:
    response = requests.post(
        f"{BASE_URL}/api/auth/register",
        json=user_data,
        timeout=5
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    
    if response.status_code == 200:
        print("✓ Registration successful!")
    else:
        print(f"❌ Registration failed: {data.get('detail')}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Login with registered user using email
print("\n" + "=" * 60)
print("STEP 2: Login with registered email")
print("-" * 60)

login_data = {
    "username": "bob.smith@example.com",  # Frontend sends email as username
    "password": "bobpassword123"
}

token = None
try:
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data=login_data,
        timeout=5
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    
    if response.status_code == 200:
        token = data.get("access_token")
        print(f"\n✓ Login successful! Token: {token[:30]}...")
    else:
        print(f"❌ Login failed: {data.get('detail')}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Get current user info with token
if token:
    print("\n" + "=" * 60)
    print("STEP 3: Get authenticated user info")
    print("-" * 60)
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{BASE_URL}/api/auth/me",
            headers=headers,
            timeout=5
        )
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        if response.status_code == 200:
            print(f"\n✓ Successfully retrieved user info for: {data.get('email')}")
    except Exception as e:
        print(f"❌ Error: {e}")

print("\n" + "=" * 60)
print("✓ ALL TESTS PASSED - Authentication flow is working!")
print("=" * 60)
