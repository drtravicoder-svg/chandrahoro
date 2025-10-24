# 🚀 Quick Reference: Authentication System

**Quick lookup guide for authentication implementation**

---

## 🔗 API Endpoints

### Authentication Endpoints
```
POST /api/v1/auth/register
  Body: { email, username, password, full_name? }
  Response: { access_token, refresh_token, user }

POST /api/v1/auth/login
  Body: { email, password }
  Response: { access_token, refresh_token, user }

POST /api/v1/auth/logout
  Headers: Authorization: Bearer <token>
  Response: { message: "Logged out successfully" }

GET /api/v1/auth/me
  Headers: Authorization: Bearer <token>
  Response: { id, email, username, full_name, role }
```

### Chart Endpoint (Updated)
```
POST /api/v1/chart/calculate
  Headers: Authorization: Bearer <token> (optional for guest mode)
  Body: { birth_details, preferences }
  Response: { success, data, chart_id?, message }
```

---

## 💾 Frontend API Client Methods

### Token Management
```typescript
apiClient.getToken()              // Get access token
apiClient.getRefreshToken()       // Get refresh token
apiClient.setTokens(access, refresh)  // Store tokens
apiClient.clearTokens()           // Clear all tokens
apiClient.isAuthenticated()       // Check if authenticated
```

### User Management
```typescript
apiClient.getUserInfo()           // Get cached user info
apiClient.setUserInfo(user)       // Store user info
apiClient.getCurrentUser()        // Fetch user from API
```

### Authentication Methods
```typescript
await apiClient.login({ email, password })
await apiClient.register({ email, username, password, full_name? })
await apiClient.logout()
await apiClient.continueAsGuest()
```

---

## 🎨 Frontend Components

### Using Auth Context
```typescript
import { useAuth } from '@/contexts/AuthContext';

export function MyComponent() {
  const { user, isAuthenticated, isGuest, login, logout } = useAuth();
  
  return (
    <div>
      {isAuthenticated && <p>Welcome, {user?.username}!</p>}
      {isGuest && <p>You're in guest mode</p>}
    </div>
  );
}
```

### Using Protected Route
```typescript
import { ProtectedRoute } from '@/components/ProtectedRoute';

export function MyPage() {
  return (
    <ProtectedRoute requiredRole="individual">
      <div>Protected content</div>
    </ProtectedRoute>
  );
}
```

---

## 🔐 Backend Dependencies

### Using Guest User Support
```python
from fastapi import Depends
from app.core.rbac import get_current_user_or_guest

@router.post("/calculate")
async def calculate_chart(
    request: ChartRequest,
    user = Depends(get_current_user_or_guest),
    db: AsyncSession = Depends(get_db),
):
    # user can be authenticated or guest
    if user.id != "guest-demo-user":
        # Save to database
        pass
```

---

## 📝 Environment Variables

### Backend (.env)
```env
# Guest Mode
ALLOW_GUEST_MODE=true
GUEST_USER_EMAIL=guest@demo.local
GUEST_USER_ID=guest-demo-user

# JWT
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_ALLOW_GUEST_MODE=true
```

---

## 🧪 Testing Commands

### Test Guest Mode
```bash
# 1. Navigate to login page
curl http://localhost:3000/login

# 2. Click "Continue as Guest"
# 3. Check localStorage
localStorage.getItem('auth_token')
localStorage.getItem('user_info')
```

### Test Registration
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "TestPassword123"
  }'
```

### Test Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPassword123"
  }'
```

### Test Chart Calculation (Authenticated)
```bash
curl -X POST http://localhost:8000/api/v1/chart/calculate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{
    "birth_details": {...},
    "preferences": {...}
  }'
```

---

## 🐛 Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| "Unauthorized" error | Check token in localStorage, re-login if expired |
| Guest mode not working | Set `ALLOW_GUEST_MODE=true` in backend .env |
| Charts not saving | Check if user is authenticated (not guest) |
| CORS errors | Verify `CORS_ORIGINS` includes frontend URL |
| Token not sent | Check Authorization header in request |
| 401 redirect loop | Clear localStorage and re-login |

---

## 📊 Database Queries

### Check Users
```sql
SELECT id, email, username, role, is_active FROM users;
```

### Check Charts
```sql
SELECT id, user_id, name, birth_date, created_at FROM birth_charts;
```

### Check Guest Charts (should be empty)
```sql
SELECT COUNT(*) FROM birth_charts WHERE user_id = 'guest-demo-user';
```

### Check User's Charts
```sql
SELECT * FROM birth_charts 
WHERE user_id = (SELECT id FROM users WHERE email = 'test@example.com');
```

---

## 🔄 Token Flow

```
1. User logs in
   ↓
2. Backend returns access_token + refresh_token
   ↓
3. Frontend stores both in localStorage
   ↓
4. Frontend adds access_token to Authorization header
   ↓
5. Backend validates token
   ↓
6. If valid: process request
   If invalid: return 401
   ↓
7. Frontend catches 401: clear tokens, redirect to login
```

---

## 📱 Pages & Routes

| Route | Purpose | Auth Required |
|-------|---------|---------------|
| `/` | Home page | No |
| `/login` | Login page | No |
| `/register` | Registration page | No |
| `/chart` | Chart display | No (guest OK) |
| `/my-charts` | Saved charts | Yes |
| `/profile` | User profile | Yes |

---

## ✅ Checklist for New Features

When adding new authenticated features:
- [ ] Add `user = Depends(get_current_user_or_guest)` to endpoint
- [ ] Check if user is guest: `if user.id != "guest-demo-user"`
- [ ] Save data with `user_id` association
- [ ] Add error handling for 401 responses
- [ ] Test with both authenticated and guest users
- [ ] Update documentation

---

*Quick Reference - October 23, 2025*

