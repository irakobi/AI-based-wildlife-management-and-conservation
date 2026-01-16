# scripts/test_authentication.py
"""
Comprehensive test script for Authentication endpoints
Tests registration, login, token refresh, profile, and password change
"""

import requests
import json
from datetime import datetime
from typing import Dict, Any, Optional

# API Configuration
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

# Store tokens globally for reuse
access_token = None
refresh_token = None
test_user_data = None

def print_section(title: str):
    """Print section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def print_result(test_name: str, success: bool, details: str = ""):
    """Print test result"""
    status = "✅ PASSED" if success else "❌ FAILED"
    print(f"{test_name:40} {status}")
    if details:
        print(f"  Details: {details}")

def test_registration_with_email():
    """Test user registration with email"""
    print_section("TEST 1: Registration with Email")
    
    registration_data = {
        "full_name": "Jane Smith",
        "email": f"jane.smith.{datetime.now().timestamp()}@example.com",  # Unique email
        "occupation": "Wildlife Researcher",
        "password": "SecurePass123",
        "password_confirm": "SecurePass123",
        "organization": "Rwanda Wildlife Conservation"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/register",
            json=registration_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2, default=str)}")
        
        if response.status_code == 201:
            global access_token, refresh_token, test_user_data
            access_token = data.get("access_token")
            refresh_token = data.get("refresh_token")
            test_user_data = data.get("user")
            print_result("Registration with email", True)
            return True
        else:
            print_result("Registration with email", False, data.get("detail", "Unknown error"))
            return False
            
    except Exception as e:
        print_result("Registration with email", False, str(e))
        return False

def test_registration_with_phone():
    """Test user registration with phone number"""
    print_section("TEST 2: Registration with Phone Number")
    
    registration_data = {
        "full_name": "John Doe",
        "phone_number": f"+25078812{int(datetime.now().timestamp()) % 10000}",  # Unique phone
        "occupation": "Field Officer",
        "password": "TestPass456",
        "password_confirm": "TestPass456",
        "organization": "Conservation Initiative"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/register",
            json=registration_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2, default=str)}")
        
        success = response.status_code == 201
        print_result("Registration with phone", success)
        return success
            
    except Exception as e:
        print_result("Registration with phone", False, str(e))
        return False

def test_registration_validation():
    """Test registration validation (passwords don't match)"""
    print_section("TEST 3: Registration Validation (Should Fail)")
    
    registration_data = {
        "full_name": "Test User",
        "email": "test@example.com",
        "password": "Pass123",
        "password_confirm": "DifferentPass456"  # Intentionally different
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/register",
            json=registration_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        # Should fail with 422 (validation error)
        success = response.status_code == 422
        print_result("Password mismatch validation", success, "Correctly rejected mismatched passwords" if success else "Failed to validate")
        return success
            
    except Exception as e:
        print_result("Password mismatch validation", False, str(e))
        return False

def test_login_with_email():
    """Test login with email"""
    print_section("TEST 4: Login with Email")
    
    if not test_user_data or not test_user_data.get("email"):
        print("Skipping: No test user email available")
        return False
    
    login_data = {
        "identifier": test_user_data["email"],
        "password": "SecurePass123"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2, default=str)}")
        
        if response.status_code == 200:
            global access_token, refresh_token
            access_token = data.get("access_token")
            refresh_token = data.get("refresh_token")
            print_result("Login with email", True)
            return True
        else:
            print_result("Login with email", False, data.get("detail", "Unknown error"))
            return False
            
    except Exception as e:
        print_result("Login with email", False, str(e))
        return False

def test_login_wrong_password():
    """Test login with wrong password (should fail)"""
    print_section("TEST 5: Login with Wrong Password (Should Fail)")
    
    if not test_user_data or not test_user_data.get("email"):
        print("Skipping: No test user email available")
        return False
    
    login_data = {
        "identifier": test_user_data["email"],
        "password": "WrongPassword123"  # Intentionally wrong
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        # Should fail with 401
        success = response.status_code == 401
        print_result("Wrong password rejection", success, "Correctly rejected wrong password" if success else "Failed to reject")
        return success
            
    except Exception as e:
        print_result("Wrong password rejection", False, str(e))
        return False

def test_get_current_user():
    """Test getting current user profile"""
    print_section("TEST 6: Get Current User Profile")
    
    if not access_token:
        print("Skipping: No access token available")
        return False
    
    try:
        response = requests.get(
            f"{API_BASE}/auth/me",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2, default=str)}")
        
        success = response.status_code == 200
        print_result("Get current user profile", success)
        return success
            
    except Exception as e:
        print_result("Get current user profile", False, str(e))
        return False

def test_unauthorized_access():
    """Test accessing protected endpoint without token"""
    print_section("TEST 7: Unauthorized Access (Should Fail)")
    
    try:
        response = requests.get(
            f"{API_BASE}/auth/me"
            # No Authorization header
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        # Should fail with 401 or 403
        success = response.status_code in [401, 403]
        print_result("Unauthorized access blocked", success, "Correctly blocked unauthorized access" if success else "Failed to block")
        return success
            
    except Exception as e:
        print_result("Unauthorized access blocked", False, str(e))
        return False

def test_refresh_token():
    """Test token refresh"""
    print_section("TEST 8: Refresh Access Token")
    
    if not refresh_token:
        print("Skipping: No refresh token available")
        return False
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/refresh",
            headers={"Authorization": f"Bearer {refresh_token}"}
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2, default=str)}")
        
        if response.status_code == 200:
            global access_token
            access_token = data.get("access_token")  # Update with new token
            print_result("Token refresh", True)
            return True
        else:
            print_result("Token refresh", False, data.get("detail", "Unknown error"))
            return False
            
    except Exception as e:
        print_result("Token refresh", False, str(e))
        return False

def test_change_password():
    """Test password change"""
    print_section("TEST 9: Change Password")
    
    if not access_token:
        print("Skipping: No access token available")
        return False
    
    password_data = {
        "current_password": "SecurePass123",
        "new_password": "NewSecure456",
        "new_password_confirm": "NewSecure456"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/change-password",
            json=password_data,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        success = response.status_code == 200
        print_result("Change password", success)
        return success
            
    except Exception as e:
        print_result("Change password", False, str(e))
        return False

def test_login_with_new_password():
    """Test login with new password after change"""
    print_section("TEST 10: Login with New Password")
    
    if not test_user_data or not test_user_data.get("email"):
        print("Skipping: No test user email available")
        return False
    
    login_data = {
        "identifier": test_user_data["email"],
        "password": "NewSecure456"  # New password
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2, default=str)}")
        
        success = response.status_code == 200
        print_result("Login with new password", success)
        return success
            
    except Exception as e:
        print_result("Login with new password", False, str(e))
        return False

def test_logout():
    """Test logout"""
    print_section("TEST 11: Logout")
    
    if not access_token:
        print("Skipping: No access token available")
        return False
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/logout",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        success = response.status_code == 200
        print_result("Logout", success)
        return success
            
    except Exception as e:
        print_result("Logout", False, str(e))
        return False

def run_all_authentication_tests():
    """Run all authentication tests"""
    print("\n" + "🔐" * 30)
    print("  WILDLIFE CONSERVATION - AUTHENTICATION TESTS")
    print("🔐" * 30)
    
    results = {}
    
    # Run tests in sequence
    results["registration_email"] = test_registration_with_email()
    results["registration_phone"] = test_registration_with_phone()
    results["registration_validation"] = test_registration_validation()
    results["login_email"] = test_login_with_email()
    results["login_wrong_password"] = test_login_wrong_password()
    results["get_profile"] = test_get_current_user()
    results["unauthorized_access"] = test_unauthorized_access()
    results["token_refresh"] = test_refresh_token()
    results["change_password"] = test_change_password()
    results["login_new_password"] = test_login_with_new_password()
    results["logout"] = test_logout()
    
    # Summary
    print("\n" + "=" * 60)
    print("  TEST RESULTS SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for r in results.values() if r)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:40} {status}")
    
    print("\n" + "=" * 60)
    print(f"Overall: {passed}/{total} tests passed ({(passed/total)*100:.1f}%)")
    print("=" * 60)
    
    if passed == total:
        print("\n🎉 All authentication tests passed!")
        print("Your authentication system is working correctly.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the details above.")
    
    print("\n📋 Next Steps:")
    print("1. Fix any failed tests")
    print("2. Test from mobile app")
    print("3. Protect your submission endpoints with authentication")
    print("4. Enable email verification (future)")
    print("5. Add password reset flow (future)")

if __name__ == "__main__":
    try:
        run_all_authentication_tests()
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure your FastAPI server is running on http://localhost:8000")
        print("Run: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"❌ Test execution failed: {e}")
        import traceback
        traceback.print_exc()