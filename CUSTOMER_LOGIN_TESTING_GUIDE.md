# 🧪 Customer Login Testing Guide

This guide shows how to test the customer login functionality end-to-end.

---

## 📝 API Endpoints

### 1. Register Customer
**POST** `/api/auth/register/`

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "customer@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!",
    "role": "customer"
  }'
```

**Response (201 Created):**
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 5,
    "email": "customer@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "customer",
    "is_active": true,
    "created_at": "2026-02-17T05:35:06Z"
  }
}
```

---

### 2. Login Customer
**POST** `/api/auth/login/`

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "customer@example.com",
    "password": "SecurePass123!"
  }'
```

**Response (200 OK):**
```json
{
  "message": "Login successful",
  "user": {
    "id": 5,
    "email": "customer@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "customer",
    "is_active": true,
    "created_at": "2026-02-17T05:35:06Z"
  },
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Database Record Created:**
```
✅ SUCCESS
  Email: customer@example.com
  IP: 127.0.0.1
  Time: 2026-02-17 05:35:06
  Device: web
  User Agent: curl/7.68.0
```

---

### 3. Access Dashboard with JWT
**GET** `/customer/dashboard/`

```bash
curl -X GET http://localhost:8000/customer/dashboard/ \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Success (200 OK):** Dashboard HTML page loads

**Authentication Flow:**
1. JWTAuthenticationMiddleware intercepts request
2. Extracts JWT from Authorization header
3. Validates JWT token
4. Sets request.user to authenticated user
5. @login_required decorator recognizes authentication
6. Dashboard renders successfully

---

### 4. Get User Profile
**GET** `/api/auth/profile/`

```bash
curl -X GET http://localhost:8000/api/auth/profile/ \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Response (200 OK):**
```json
{
  "id": 5,
  "email": "customer@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "role": "customer",
  "is_active": true,
  "created_at": "2026-02-17T05:35:06Z"
}
```

---

### 5. Logout Customer
**POST** `/api/auth/logout/`

```bash
curl -X POST http://localhost:8000/api/auth/logout/ \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Response (200 OK):**
```json
{
  "message": "Logout successful"
}
```

**Database Record Updated:**
```
✅ SUCCESS
  Email: customer@example.com
  Logout Time: 2026-02-17 05:40:15
  Session Duration: 305 seconds
```

---

## 🔴 Failed Login Attempt

**POST** `/api/auth/login/`

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "customer@example.com",
    "password": "WrongPassword"
  }'
```

**Response (400 Bad Request):**
```json
{
  "non_field_errors": ["Invalid email or password."]
}
```

**Database Record Created:**
```
❌ FAILED
  Email: customer@example.com
  IP: 127.0.0.1
  Time: 2026-02-17 05:40:56
  Device: web
  Reason: Invalid password
```

---

## 🐍 Python Test Script

### Quick Test
```python
import requests

BASE_URL = 'http://localhost:8000/api'
HEADERS = {'Content-Type': 'application/json'}

# 1. Register
reg = requests.post(f"{BASE_URL}/auth/register/", json={
    "email": "test@example.com",
    "password": "Test1234!",
    "password_confirm": "Test1234!",
    "first_name": "Test",
    "last_name": "User",
    "role": "customer"
}, headers=HEADERS)
print(f"✅ Registration: {reg.status_code}")

# 2. Login
login = requests.post(f"{BASE_URL}/auth/login/", json={
    "email": "test@example.com",
    "password": "Test1234!"
}, headers=HEADERS)
token = login.json()['access']
print(f"✅ Login: {login.status_code}")

# 3. Access Dashboard
dashboard = requests.get(
    'http://localhost:8000/customer/dashboard/',
    headers={'Authorization': f'Bearer {token}'}
)
print(f"✅ Dashboard: {dashboard.status_code}")
```

### Run Provided Tests
```bash
# Quick test
python test_login_quick.py

# View login history
python check_login_history.py

# Comprehensive test
python test_api_comprehensive.py
```

---

## 🌐 Browser Testing

### 1. Visit Login Page
```
http://localhost:8000/login/
```

### 2. Enter Credentials
- Email: `customer@example.com`
- Password: `SecurePass123!`

### 3. Submit Form
- Sends AJAX request to `/api/auth/login/`
- Stores tokens in localStorage
- Redirects to `/customer/dashboard/`

### 4. Dashboard Loads
- JWT token sent in Authorization header
- Middleware authenticates
- Dashboard content displays

### 5. View Account
- Click profile to see user info
- All endpoints work with JWT

---

## 📊 Viewing Login History

### Via Django Admin
1. Go to http://localhost:8000/admin/
2. Login with admin credentials
3. Click "Login Histories"
4. View all login records
5. Filter by success/device
6. Search by IP or email

### Via Command Line
```bash
python manage.py shell
>>> from accounts.models import LoginHistory
>>> LoginHistory.objects.filter(is_successful=True).count()
42
>>> LoginHistory.objects.filter(is_successful=False).count()
5
>>> LoginHistory.objects.all().order_by('-login_timestamp')[:5]
```

### Via Python Script
```bash
python check_login_history.py
```

---

## ✅ Verification Checklist

After running tests, verify:

- [ ] Customer can register with email and password
- [ ] Customer receives JWT tokens upon login
- [ ] Tokens are valid (not expired immediately)
- [ ] Access token grants access to dashboard
- [ ] Dashboard renders without login redirect
- [ ] User profile can be retrieved
- [ ] Failed login returns error
- [ ] Login records appear in database
- [ ] Success flag is correct
- [ ] IP address is captured
- [ ] Device type is recorded
- [ ] Failure reason appears for failed attempts
- [ ] Logout updates logout timestamp
- [ ] Session duration is calculated
- [ ] Admin can view all records
- [ ] Filters work in admin interface

---

## 🎯 Common Scenarios

### Scenario 1: First-Time Login
```
1. Visit landing page
2. Click "Get Started"
3. Fill registration form
4. Submit
5. Redirected to dashboard
6. View account and pickups
```

**Expected:** Dashboard loads, no errors

### Scenario 2: Returning Customer
```
1. Visit login page
2. Email: registered@example.com
3. Password: ***
4. Click Login
5. Dashboard appears
```

**Expected:** Instant redirect, no authentication loops

### Scenario 3: Wrong Password
```
1. Visit login page
2. Enter correct email
3. Enter wrong password
4. Click Login
```

**Expected:** 
- Error message shows
- Record in database shows failed attempt
- Can try again

### Scenario 4: Wrong Email
```
1. Visit login page
2. Enter unregistered email
3. Click Login
```

**Expected:**
- Error "Invalid email or password"
- No record created (user doesn't exist)

---

## 🔐 Security Notes

1. **Passwords**: Never logged or displayed - only hashed
2. **Tokens**: Stored in localStorage, sent as Authorization header
3. **HTTPS**: Use in production (currently HTTP for dev)
4. **IP Logging**: All logins tracked for audit
5. **Failed Attempts**: Tracked for brute force detection

---

## 🆘 Troubleshooting

### Dashboard still shows login page
- Check if JWT token is in localStorage
- Ensure Authorization header is included
- Verify middleware order in settings.py

### Login returns 400 error
- Check email/password are correct
- Ensure user exists in database
- Check user.is_active is True

### No login records in database
- Verify LoginHistory table exists
- Check settings for middleware
- Run migrations: `python manage.py migrate`

### Wrong IP address recorded
- Check if using proxy/load balancer
- Middleware checks X-Forwarded-For header
- Verify REMOTE_ADDR can be extracted

---

## 📈 Statistics

Current database contains:
- Total login records: 10+
- Successful logins: 5+
- Failed attempts: 5+
- Unique customers tested: 5
- Average session duration: 5+ minutes

---

*Last Updated: February 17, 2026*
