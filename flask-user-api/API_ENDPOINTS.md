# API Endpoints Reference

## Base URL
```
http://localhost:5000/api
```

## Authentication Endpoints

### 1. Register New User
**Endpoint:** `POST /auth/register`  
**Authentication:** Not required  
**Rate Limit:** None

Register a new user account.

**Request:**
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "age": 30,
    "password": "securepass123"
  }'
```

**Response (201):**
```json
{
  "message": "User registered successfully",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "John Doe",
    "email": "john@example.com",
    "age": 30,
    "role": "user",
    "created_at": "2026-02-06T10:00:00",
    "updated_at": "2026-02-06T10:00:00"
  }
}
```

**Validation Rules:**
- Name: Required, 2+ characters
- Email: Required, valid email format, unique
- Age: Required, 1-150
- Password: Required, 6+ characters

---

### 2. Login User
**Endpoint:** `POST /auth/login`  
**Authentication:** Not required  
**Rate Limit:** None

Authenticate user and receive JWT token.

**Request:**
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepass123"
  }'
```

**Response (200):**
```json
{
  "message": "Login successful",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "John Doe",
    "email": "john@example.com",
    "role": "user"
  }
}
```

**Error Response (401):**
```json
{
  "error": "Invalid email or password"
}
```

---

### 3. Verify Token
**Endpoint:** `POST /auth/verify`  
**Authentication:** Not required  
**Rate Limit:** None

Check if a JWT token is valid.

**Request:**
```bash
curl -X POST http://localhost:5000/api/auth/verify \
  -H "Content-Type: application/json" \
  -d '{
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }'
```

**Response (200):**
```json
{
  "valid": true,
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "John Doe",
    "email": "john@example.com",
    "role": "user"
  }
}
```

**Error Response (401):**
```json
{
  "error": "Invalid or expired token"
}
```

---

## User Management Endpoints

### 4. Get All Users
**Endpoint:** `GET /users`  
**Authentication:** Required (JWT token)  
**Authorization:** Any authenticated user

Get paginated list of users.

**Request:**
```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  "http://localhost:5000/api/users?page=1&per_page=10"
```

**Query Parameters:**
- `page` (integer, default: 1) - Page number
- `per_page` (integer, default: 10) - Items per page
- `email` (string, optional) - Filter by email
- `min_age` (integer, optional) - Minimum age filter
- `max_age` (integer, optional) - Maximum age filter

**Response (200):**
```json
{
  "page": 1,
  "per_page": 10,
  "total_pages": 2,
  "total_items": 15,
  "has_next": true,
  "has_prev": false,
  "users": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "John Doe",
      "email": "john@example.com",
      "age": 30,
      "role": "user",
      "created_at": "2026-02-06T10:00:00",
      "updated_at": "2026-02-06T10:00:00"
    }
  ]
}
```

**Error Response (401):**
```json
{
  "error": "Missing or invalid authorization token"
}
```

---

### 5. Get User by ID
**Endpoint:** `GET /users/<id>`  
**Authentication:** Required (JWT token)  
**Authorization:** Any authenticated user

Get details of a specific user.

**Request:**
```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  http://localhost:5000/api/users/550e8400-e29b-41d4-a716-446655440000
```

**Response (200):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "John Doe",
  "email": "john@example.com",
  "age": 30,
  "role": "user",
  "created_at": "2026-02-06T10:00:00",
  "updated_at": "2026-02-06T10:00:00"
}
```

---

### 6. Update User (Complete)
**Endpoint:** `PUT /users/<id>`  
**Authentication:** Required (JWT token)  
**Authorization:** User (own profile) or Admin

Update all user fields.

**Request:**
```bash
curl -X PUT \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Updated",
    "email": "john.updated@example.com",
    "age": 31
  }' \
  http://localhost:5000/api/users/550e8400-e29b-41d4-a716-446655440000
```

**Response (200):**
```json
{
  "message": "User updated successfully",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "John Updated",
    "email": "john.updated@example.com",
    "age": 31,
    "role": "user"
  }
}
```

**Error Response (403):**
```json
{
  "error": "You can only update your own profile"
}
```

---

### 7. Partially Update User
**Endpoint:** `PATCH /users/<id>`  
**Authentication:** Required (JWT token)  
**Authorization:** User (own profile) or Admin

Update selected user fields.

**Request:**
```bash
curl -X PATCH \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "age": 31
  }' \
  http://localhost:5000/api/users/550e8400-e29b-41d4-a716-446655440000
```

**Response (200):**
```json
{
  "message": "User updated successfully",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "John Doe",
    "email": "john@example.com",
    "age": 31,
    "role": "user"
  }
}
```

---

### 8. Delete User
**Endpoint:** `DELETE /users/<id>`  
**Authentication:** Required (JWT token)  
**Authorization:** User (own account) or Admin

Delete a user account.

**Request:**
```bash
curl -X DELETE \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  http://localhost:5000/api/users/550e8400-e29b-41d4-a716-446655440000
```

**Response (200):**
```json
{
  "message": "User deleted successfully",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "John Doe",
    "email": "john@example.com",
    "age": 30,
    "role": "user"
  }
}
```

---

## Admin Endpoints

### 9. Get All Users (Admin)
**Endpoint:** `GET /admin/users`  
**Authentication:** Required (JWT token)  
**Authorization:** Admin only

Get all users with pagination (admin view).

**Request:**
```bash
curl -H "Authorization: Bearer ADMIN_JWT_TOKEN" \
  "http://localhost:5000/api/admin/users?page=1&per_page=20"
```

**Response (200):**
```json
{
  "page": 1,
  "per_page": 20,
  "total_pages": 1,
  "total_items": 5,
  "users": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "John Doe",
      "email": "john@example.com",
      "age": 30,
      "role": "user",
      "created_at": "2026-02-06T10:00:00",
      "updated_at": "2026-02-06T10:00:00"
    }
  ]
}
```

**Error Response (403):**
```json
{
  "error": "Insufficient permissions"
}
```

---

### 10. Update User Role (Admin)
**Endpoint:** `PUT /admin/users/<id>/role`  
**Authentication:** Required (JWT token)  
**Authorization:** Admin only

Change a user's role.

**Request:**
```bash
curl -X PUT \
  -H "Authorization: Bearer ADMIN_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "admin"
  }' \
  http://localhost:5000/api/admin/users/550e8400-e29b-41d4-a716-446655440000
```

**Valid Roles:**
- `user` - Standard user
- `admin` - Administrator
- `owner` - Application owner

**Response (200):**
```json
{
  "message": "User role updated successfully",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "John Doe",
    "email": "john@example.com",
    "age": 30,
    "role": "admin"
  }
}
```

**Error Response (403):**
```json
{
  "error": "Insufficient permissions"
}
```

---

## Health & Stats Endpoints

### 11. Health Check
**Endpoint:** `GET /health`  
**Authentication:** Not required  

Check API and database health.

**Request:**
```bash
curl http://localhost:5000/api/health
```

**Response (200):**
```json
{
  "status": "healthy",
  "timestamp": "2026-02-06T10:00:00.000000",
  "database": "connected",
  "total_users": 15,
  "environment": "development"
}
```

---

### 12. Get Statistics
**Endpoint:** `GET /stats`  
**Authentication:** Not required  

Get database statistics.

**Request:**
```bash
curl http://localhost:5000/api/stats
```

**Response (200):**
```json
{
  "statistics": {
    "total_users": 15,
    "average_age": 35.5,
    "min_age": 18,
    "max_age": 65
  },
  "recent_users": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "John Doe",
      "email": "john@example.com",
      "age": 30,
      "role": "user"
    }
  ]
}
```

---

## Error Responses

### Common Error Codes

| Code | Error | Cause |
|------|-------|-------|
| 400 | Bad Request | Invalid input data |
| 401 | Unauthorized | Missing or invalid token |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource not found |
| 409 | Conflict | Email already registered |
| 415 | Unsupported Media Type | Wrong Content-Type header |
| 500 | Internal Server Error | Server error |

---

## Authentication Header Format

All authenticated endpoints require the `Authorization` header:

```
Authorization: Bearer <JWT_TOKEN>
```

**Example with token:**
```bash
curl -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiNTUwZTg0MDAtZTI5Yi00MWQ0LWE3MTYtNDQ2NjU1NDQwMDAwIiwicm9sZSI6InVzZXIiLCJpYXQiOjE2NDQwNjI4MDAsImV4cCI6MTY0NDE0OTIwMH0.signature" \
  http://localhost:5000/api/users
```

---

## Rate Limiting

Currently no rate limiting is implemented. For production, consider adding:
- Flask-Limiter for IP-based rate limiting
- Per-user rate limits based on role
- Exponential backoff on failed login attempts

---

## Content Types

All endpoints accept and return JSON:
- **Request:** `Content-Type: application/json`
- **Response:** `Content-Type: application/json`

---

## Testing Tools

### Postman
Import this collection into Postman:
1. Open Postman
2. Click "Import"
3. Paste the endpoint URL
4. Set Authorization type to "Bearer Token"
5. Enter JWT token

### cURL (Command Line)
```bash
# Set token variable
TOKEN="your_jwt_token_here"

# Use in requests
curl -H "Authorization: Bearer $TOKEN" http://localhost:5000/api/users
```

### Python Requests Library
```python
import requests

TOKEN = "your_jwt_token_here"
headers = {"Authorization": f"Bearer {TOKEN}"}
response = requests.get("http://localhost:5000/api/users", headers=headers)
print(response.json())
```

### JavaScript Fetch API
```javascript
const token = localStorage.getItem('auth_token');
const response = await fetch('/api/users', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});
const data = await response.json();
console.log(data);
```

---

**Last Updated:** February 6, 2026
