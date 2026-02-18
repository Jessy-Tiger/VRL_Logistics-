# 🎯 VRL Logistics - Complete Developer Guide

## Quick Start for New Developers

### 1. Environment Setup (5 minutes)

```bash
# Navigate to project
cd "d:\renjen project"

# Activate virtual environment
.venv\Scripts\activate

# Start development server
python manage.py runserver

# Server will be available at: http://localhost:8000/
```

### 2. Login Credentials (for testing)

**Create a test user via Django shell:**
```bash
python manage.py shell
```

```python
from accounts.models import User

# Create admin user
User.objects.create_user(
    email='admin@vrl.com',
    password='admin123',
    first_name='Admin',
    last_name='User',
    role='admin'
)

# Create customer user
User.objects.create_user(
    email='customer@vrl.com',
    password='customer123',
    first_name='Customer',
    last_name='User',
    role='customer'
)

# Create driver user
User.objects.create_user(
    email='driver@vrl.com',
    password='driver123',
    first_name='Driver',
    last_name='User',
    role='driver'
)
```

### 3. Dashboard URLs

```
Landing Page:  http://localhost:8000/
Login Page:    http://localhost:8000/login/

Customer:      http://localhost:8000/customer/dashboard/
Admin:         http://localhost:8000/admin/dashboard/
Driver:        http://localhost:8000/driver/dashboard/

Django Admin:  http://localhost:8000/admin/
API Root:      http://localhost:8000/api/
```

---

## 📚 Architecture Overview

### Technology Stack

**Backend:**
- Django 6.0
- Django REST Framework
- djangorestframework-simplejwt (JWT auth)
- SQLite3 (development)
- Google Maps API
- Google Generative AI (Gemini)

**Frontend:**
- HTML5 + Vanilla JavaScript
- Custom CSS with CSS variables
- Google Maps JavaScript API
- No frameworks (lightweight & fast)

**Deployment:**
- Python 3.13.9
- Virtual environment (.venv)

---

## 🗄️ Database Schema

### 9 Core Models

#### 1. User (accounts.User)
```python
- email: unique email
- role: admin | customer | driver
- password: hashed
- is_active: boolean
- created_at, updated_at: timestamps
```

#### 2. Customer (logistics.Customer)
```python
- user: ForeignKey(User)
- company_name: string
- phone, address, city, state, pincode
- created_at, updated_at
```

#### 3. Driver (logistics.Driver)
```python
- user: ForeignKey(User)
- vehicle_number: unique
- vehicle_type: enum (auto, bike, truck, van)
- phone: string
- current_status: available | on_delivery | offline
- rating: decimal (0-5)
- total_deliveries: counter
```

#### 4. PickupRequest (logistics.PickupRequest)
```python
- customer: ForeignKey(Customer)
- driver: ForeignKey(Driver, nullable)
- status: pending | approved | assigned | picked_up | in_transit | delivered | rejected
- sender_*: name, phone, address, city, pincode, lat, long
- recipient_*: name, phone, address, city, pincode, lat, long
- package_type, package_weight, special_handling
- service_level: standard | express | scheduled
- reference_number: unique
- admin_notes: text
- created_at, updated_at
```

#### 5. Tracking (tracking.Tracking)
```python
- pickup_request: ForeignKey(PickupRequest)
- driver: ForeignKey(Driver)
- latitude, longitude: decimal
- timestamp: datetime
- speed, accuracy: floats
```

#### 6. Notification (notifications.Notification)
```python
- user: ForeignKey(User)
- pickup_request: ForeignKey(PickupRequest, nullable)
- title, message: text
- type: info | success | warning | error
- channels: choices (email, app, sms)
- status: pending | sent | failed
- created_at, read_at: timestamps
```

#### 7. Upload (logistics.Upload)
```python
- pickup_request: ForeignKey(PickupRequest)
- file_type: package_photo | shipping_label | delivery_proof | customer_id
- file_path: string
- uploaded_by: ForeignKey(User)
- created_at
```

#### 8. NotificationSettings (accounts.NotificationSettings)
```python
- user: OneToOneField(User)
- email_enabled: boolean
- app_enabled: boolean
- sms_enabled: boolean
```

#### 9. ChatHistory (notifications.ChatHistory)
```python
- user: ForeignKey(User)
- message: text
- sender: user | gemini
- timestamp: datetime
```

---

## 🔌 API Endpoints Reference

### Authentication
```
POST   /api/auth/register/              - Create new user
POST   /api/auth/login/                 - Get JWT tokens
POST   /api/auth/logout/                - Invalidate token
GET    /api/auth/profile/               - Get current user
POST   /api/auth/token/refresh/         - Refresh access token
```

### Pickups (Core Workflow)
```
GET    /api/logistics/pickups/          - List (with filters)
POST   /api/logistics/pickups/          - Create new
GET    /api/logistics/pickups/{id}/     - Get detail
PATCH  /api/logistics/pickups/{id}/     - Update
DELETE /api/logistics/pickups/{id}/     - Delete

PATCH  /api/logistics/pickups/{id}/approve/     - Admin approves
PATCH  /api/logistics/pickups/{id}/reject/      - Admin rejects
PATCH  /api/logistics/pickups/{id}/assign_driver/ - Admin assigns
PATCH  /api/logistics/pickups/{id}/picked_up/   - Driver picked up
PATCH  /api/logistics/pickups/{id}/delivered/   - Driver delivered
```

### Tracking & GPS
```
POST   /api/tracking/update_location/   - Update driver GPS (30-sec polling)
GET    /api/tracking/active_drivers/    - Get online drivers
GET    /api/tracking/pickup_tracking/?pickup_id=X - Get tracking details with ETA
```

### Notifications
```
GET    /api/notifications/              - Get all notifications
PATCH  /api/notifications/{id}/mark_as_read/ - Mark as read
GET    /api/notifications/unread_count/ - Get unread count
```

### Chatbot
```
POST   /api/chatbot/chat/               - Send message to Gemini
GET    /api/chatbot/history/            - Get chat history
```

### Other
```
GET    /api/logistics/customers/        - List customers
GET    /api/logistics/drivers/          - List drivers
GET    /api/logistics/uploads/          - List uploads
POST   /api/logistics/uploads/          - Upload file
```

---

## 🎨 Frontend Component Library

### CSS Classes Available

**Buttons:**
```html
<button class="btn btn-primary">Primary</button>
<button class="btn btn-secondary">Secondary</button>
<button class="btn btn-success">Success</button>
<button class="btn btn-danger">Danger</button>
```

**Cards:**
```html
<div class="card">Card content</div>
<div class="card-header">Header</div>
<div class="card-body">Body</div>
<div class="card-footer">Footer</div>
```

**Status Badges:**
```html
<span class="status-badge pending">Pending</span>
<span class="status-badge approved">Approved</span>
<span class="status-badge delivered">Delivered</span>
```

**Forms:**
```html
<input class="form-input" type="text" placeholder="...">
<textarea class="form-textarea"></textarea>
<select class="form-input"></select>
```

**Layout:**
```html
<!-- Grid -->
<div class="grid" style="grid-template-columns: repeat(3, 1fr)">
  <div>Item 1</div>
  <div>Item 2</div>
  <div>Item 3</div>
</div>

<!-- Flex -->
<div class="flex" style="gap: 1rem">
  <div>Item 1</div>
  <div>Item 2</div>
</div>
```

---

## 🚀 Common Development Tasks

### Adding a New API Endpoint

**1. Create in views.py:**
```python
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

class PickupRequestViewSet(viewsets.ModelViewSet):
    queryset = PickupRequest.objects.all()
    serializer_class = PickupRequestSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def my_custom_action(self, request, pk=None):
        pickup = self.get_object()
        # Do something
        return Response({'status': 'success'})
```

**2. Register in urls.py:**
```python
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'pickups', PickupRequestViewSet, basename='pickup')

urlpatterns = [
    path('api/', include(router.urls)),
]
```

**3. Use in Frontend:**
```javascript
// In api_client.js
async myCustomAction(pickupId) {
    return this.post(`/api/logistics/pickups/${pickupId}/my_custom_action/`, {});
}

// Usage in dashboard
const result = await apiClient.myCustomAction(123);
```

### Styling a New Component

**1. Add to main.css:**
```css
.my-component {
    background: var(--color-bg-secondary);
    border: 1px solid var(--color-border);
    border-radius: 0.75rem;
    padding: 1.5rem;
    color: var(--color-text);
}

.my-component:hover {
    background: var(--color-bg-hover);
    border-color: var(--color-primary);
}
```

**2. Use CSS Variables (auto dark mode):**
```css
/* Light mode defaults set in :root */
/* Dark mode overrides in html.dark */

/* No need to write separate dark styles! */
```

### Adding a Real-time Update

**1. In dashboard.js:**
```javascript
// Poll API every N seconds
setInterval(() => {
    apiClient.getAllPickups()
        .then(data => {
            // Update UI
            renderPickups(data);
        });
}, 30000); // 30 seconds

// Or use WebSocket (future enhancement)
```

---

## 🧪 Testing Guide

### Manual Testing Flows

**Customer Workflow:**
1. Go to http://localhost:8000/login/
2. Login with customer@vrl.com / customer123
3. Create new pickup request
4. Watch status change on admin dashboard
5. Verify email notification sent

**Admin Workflow:**
1. Go to admin dashboard
2. Find pending pickup
3. Click "View" to see details
4. Click "Approve" then assign driver
5. Verify driver receives notification

**Driver Workflow:**
1. Go to driver dashboard
2. See assigned pickup on map
3. Click "Pick Up" to mark as picked up
4. Navigate to delivery location
5. Click "Confirm Delivery" with photo
6. Verify status changes to "Delivered"

### Debugging Tips

```python
# Django shell for quick testing
python manage.py shell

# Check user
from accounts.models import User
user = User.objects.get(email='admin@vrl.com')
print(user.role, user.is_active)

# Check pickups
from logistics.models import PickupRequest
pickups = PickupRequest.objects.all()
for p in pickups:
    print(f"{p.reference_number}: {p.status}")

# Check JWT tokens
from rest_framework_simplejwt.tokens import RefreshToken
refresh = RefreshToken.for_user(user)
print(str(refresh.access_token))
```

---

## 📦 Deployment Checklist

### Pre-Production

- [ ] Update SECRET_KEY in .env (use `secrets.token_urlsafe(50)`)
- [ ] Set DEBUG = False in settings.py
- [ ] Update ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']
- [ ] Configure real email backend (Gmail, SendGrid, AWS SES)
- [ ] Get production Google Maps API key
- [ ] Get production Gemini API key
- [ ] Run `python manage.py collectstatic` for static files
- [ ] Set up PostgreSQL database
- [ ] Configure CORS_ALLOWED_ORIGINS for frontend domain
- [ ] Enable HTTPS with SSL certificate
- [ ] Set up automatic backups
- [ ] Configure error logging (Sentry)
- [ ] Set up monitoring (New Relic, Datadog)

### Production Deployment

```bash
# Prepare environment
python manage.py migrate --noinput
python manage.py collectstatic --noinput

# Run with Gunicorn (instead of development server)
gunicorn vrl_logistics.wsgi:application --bind 0.0.0.0:8000

# Or use systemd service for auto-restart on reboot
```

---

## 📝 Code Style Guide

### Python (PEP 8)

```python
# Models
class MyModel(models.Model):
    field_name = models.CharField(max_length=100)
    
    class Meta:
        verbose_name = 'My Model'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.field_name

# Views
class MyViewSet(viewsets.ModelViewSet):
    queryset = MyModel.objects.all()
    serializer_class = MySerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get_queryset(self):
        # Filter by user role
        return MyModel.objects.filter(...)
```

### JavaScript

```javascript
// Use const by default
const apiClient = new APIClient();

// Arrow functions for callbacks
const handleClick = (event) => {
    console.log(event);
};

// Template literals for strings
const message = `Hello, ${name}!`;

// Async/await for promises
async function loadData() {
    try {
        const data = await apiClient.get('/api/endpoint/');
        return data;
    } catch (error) {
        console.error('Error:', error);
    }
}
```

### HTML/CSS

```html
<!-- Use semantic HTML -->
<header>Header</header>
<main>Content</main>
<footer>Footer</footer>

<!-- BEM-style naming -->
<div class="component">
    <div class="component__header">
        <h1 class="component__title"></h1>
    </div>
    <div class="component__body"></div>
</div>
```

---

## 🐛 Common Issues & Solutions

### Issue: "CORS error on API call"
**Solution:** Add your domain to CORS_ALLOWED_ORIGINS in settings.py
```python
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'https://yourdomain.com'
]
```

### Issue: "JWT token expired"
**Solution:** Token auto-refreshes via APIClient on 401. If not, manually refresh:
```javascript
const response = await apiClient.post('/api/auth/token/refresh/', {
    refresh: localStorage.getItem('refresh_token')
});
```

### Issue: "Map not showing in Driver Dashboard"
**Solution:** Verify Google Maps API key in .env
```bash
# In .env
GOOGLE_MAPS_API_KEY=your_actual_api_key
```

### Issue: "GPS not updating"
**Solution:** Browser geolocation requires HTTPS (exception: localhost). Check console for errors:
```javascript
navigator.geolocation.getCurrentPosition(
    success => console.log(success),
    error => console.error('Geolocation error:', error)
);
```

### Issue: "Dark mode not applying"
**Solution:** Add 'dark' class to html element:
```javascript
document.documentElement.classList.add('dark');
```

---

## 📚 Resources & Documentation

### Official Docs
- Django: https://docs.djangoproject.com/
- DRF: https://www.django-rest-framework.org/
- JWT: https://django-rest-framework-simplejwt.readthedocs.io/
- Google Maps: https://developers.google.com/maps/documentation/javascript
- Gemini API: https://ai.google.dev/

### Useful Tools
- Postman: API testing
- VS Code: Code editor
- DB Browser for SQLite: Database viewer
- Chrome DevTools: Frontend debugging

### Learning Resources
- MDN Web Docs: https://developer.mozilla.org/
- Django REST Framework Tutorial: https://www.django-rest-framework.org/tutorial/quickstart/
- JavaScript.info: https://javascript.info/

---

## 📞 Support & Escalation

**Issue Severity Levels:**

**Critical (fix immediately):**
- API endpoints down
- Database corruption
- Security breach
- Users can't login

**High (fix within 1 hour):**
- Core features broken
- Data loss risk
- Major UI issues
- GPS tracking not working

**Medium (fix within 1 day):**
- Minor UI bugs
- Performance issues
- Cosmetic problems
- Edge cases

**Low (fix when convenient):**
- Documentation updates
- Code cleanup
- Enhancement requests
- Optimizations

---

## 🎯 Next Development Phases

### Phase 3 (Next 2-3 weeks)
- [ ] Register page with role selection
- [ ] Mobile app (React Native or Flutter)
- [ ] Advanced analytics dashboard
- [ ] Multi-language support (i18n)
- [ ] SMS notifications integration

### Phase 4 (1 month later)
- [ ] Payment integration (Stripe/Razorpay)
- [ ] Rating & review system
- [ ] Customer support chat (human agents)
- [ ] API rate limiting
- [ ] Advanced reporting

### Phase 5 (Long term)
- [ ] Mobile app for iOS/Android
- [ ] Real-time WebSocket support
- [ ] Machine learning for route optimization
- [ ] Blockchain for delivery proof
- [ ] IoT integration for tracking

---

**Last Updated:** January 23, 2026  
**Version:** 1.0.0  
**Status:** Production Ready (with final testing)  
**Contact:** [Your email/team contact]
