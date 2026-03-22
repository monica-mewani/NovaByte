"""
Diagnostic test for signup and login issues
"""
import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

print("\n" + "=" * 70)
print("AUTHENTICATION DIAGNOSTIC TEST")
print("=" * 70)

# Test 1: Check CORS headers
print("\n[1] Checking CORS headers from API...")
try:
    response = requests.options(f"{BASE_URL}/api/auth/register")
    print(f"Status: {response.status_code}")
    cors_headers = {k: v for k, v in response.headers.items() if 'access-control' in k.lower()}
    if cors_headers:
        for k, v in cors_headers.items():
            print(f"  {k}: {v}")
    else:
        print("  ⚠️  No CORS headers found!")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Signup endpoint
print("\n[2] Testing signup endpoint...")
signup_data = {
    "username": "diagnostic_user",
    "email": f"diagnostic_{int(time.time())}@example.com",
    "full_name": "Diagnostic User",
    "password": "testpassword123"
}

try:
    response = requests.post(
        f"{BASE_URL}/api/auth/register",
        json=signup_data,
        timeout=10
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        email = response.json().get('email')
        password = signup_data['password']
        print("✓ Signup successful")
        
        # Test 3: Login with the registered user
        print("\n[3] Testing login endpoint...")
        login_data = {
            "username": email,
            "password": password
        }
        
        try:
            login_response = requests.post(
                f"{BASE_URL}/api/auth/login",
                data=login_data,
                timeout=10,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            print(f"Status: {login_response.status_code}")
            
            if login_response.status_code == 200:
                login_data_response = login_response.json()
                print(f"Response has 'access_token': {'access_token' in login_data_response}")
                print(f"Response has 'token_type': {'token_type' in login_data_response}")
                print("✓ Login successful")
                
                # Test 4: Protected endpoint
                token = login_data_response.get('access_token')
                if token:
                    print("\n[4] Testing protected endpoint (/api/auth/me)...")
                    try:
                        me_response = requests.get(
                            f"{BASE_URL}/api/auth/me",
                            headers={"Authorization": f"Bearer {token}"},
                            timeout=10
                        )
                        print(f"Status: {me_response.status_code}")
                        if me_response.status_code == 200:
                            print(f"Response: {json.dumps(me_response.json(), indent=2)}")
                            print("✓ Protected route accessible")
                        else:
                            print(f"❌ Failed: {me_response.text}")
                    except Exception as e:
                        print(f"❌ Error: {e}")
            else:
                print(f"❌ Response: {login_response.text}")
        except Exception as e:
            print(f"❌ Error: {e}")
    else:
        print(f"Response: {response.text}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 5: Check if backend is accessible
print("\n[5] Checking backend connectivity...")
try:
    response = requests.get(f"{BASE_URL}/openapi.json", timeout=5)
    if response.status_code == 200:
        print("✓ Backend API is accessible")
    else:
        print(f"⚠️ Backend responded with status {response.status_code}")
except Exception as e:
    print(f"❌ Backend not accessible: {e}")

print("\n" + "=" * 70)
print("Diagnostic complete!")
print("=" * 70)
