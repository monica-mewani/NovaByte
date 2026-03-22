import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_auth():
    # 1. Register
    register_url = f"{BASE_URL}/api/auth/register"
    user_data = {
        "username": "testuser_script",
        "email": "test_script@example.com",
        "password": "password123"
    }
    print(f"Testing Register: {register_url}")
    try:
        response = requests.post(register_url, json=user_data)
        print(f"Register Status: {response.status_code}")
        print(f"Register Content: {response.text}")
    except Exception as e:
        print(f"Register Failed: {e}")

    # 2. Login
    login_url = f"{BASE_URL}/api/auth/login"
    login_data = {
        "username": "testuser_script",
        "password": "password123"
    }
    print(f"\nTesting Login: {login_url}")
    try:
        response = requests.post(login_url, data=login_data) # Form data for login
        print(f"Login Status: {response.status_code}")
        print(f"Login Content: {response.text}")
    except Exception as e:
        print(f"Login Failed: {e}")

if __name__ == "__main__":
    test_auth()
