"""
Test signup and login from browser perspective
"""
import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"
BROWSER_URL = "http://localhost:5175"

print("\n" + "=" * 70)
print("BROWSER AUTHENTICATION FLOW TEST")
print("=" * 70)

# Create a fresh unique user
timestamp = str(int(time.time() * 1000))
email = f"user_{timestamp}@example.com"
password = "testpass123"
username = f"user_{timestamp}"

print(f"\nTest User Created:")
print(f"  Email: {email}")
print(f"  Password: {password}")

# Test 1: Signup
print("\n[STEP 1] SIGNUP REQUEST")
print("-" * 70)

signup_payload = {
    "username": username,
    "email": email,
    "full_name": "Test User",
    "password": password
}

print(f"POST /api/auth/register")
print(f"Payload: {json.dumps(signup_payload, indent=2)}")

try:
    response = requests.post(
        f"{BASE_URL}/api/auth/register",
        json=signup_payload,
        timeout=10,
        headers={
            "Origin": BROWSER_URL,
            "Content-Type": "application/json"
        }
    )
    
    print(f"\nStatus: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        print("✓ SIGNUP SUCCESSFUL")
    else:
        print("❌ SIGNUP FAILED")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Login
print("\n" + "=" * 70)
print("[STEP 2] LOGIN REQUEST")
print("-" * 70)

login_data = {
    "username": email,
    "password": password
}

print(f"POST /api/auth/login")
print(f"Form Data: username={email}, password=***")

try:
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data=login_data,
        timeout=10,
        headers={
            "Origin": BROWSER_URL,
            "Content-Type": "application/x-www-form-urlencoded"
        }
    )
    
    print(f"\nStatus: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        token = data.get('access_token')
        print(f"Token: {token[:50]}...")
        print("✓ LOGIN SUCCESSFUL")
        
        # Test 3: Get user info
        print("\n" + "=" * 70)
        print("[STEP 3] PROTECTED ROUTE TEST (/api/auth/me)")
        print("-" * 70)
        
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Origin": BROWSER_URL,
            }
            me_response = requests.get(
                f"{BASE_URL}/api/auth/me",
                headers=headers,
                timeout=10
            )
            
            print(f"Status: {me_response.status_code}")
            
            if me_response.status_code == 200:
                user_info = me_response.json()
                print(f"Response: {json.dumps(user_info, indent=2)}")
                print("✓ PROTECTED ROUTE ACCESS SUCCESSFUL")
            else:
                print(f"❌ Failed: {me_response.text}")
        except Exception as e:
            print(f"❌ Error: {e}")
    else:
        print(f"❌ Response: {response.json()}")
        print("❌ LOGIN FAILED")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 70)
print("✓ AUTHENTICATION FLOW TEST COMPLETE")
print("Frontend should be able to signup and login successfully")
print("=" * 70)
