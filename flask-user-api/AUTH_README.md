# Flask User Management API with JWT Authentication

A complete Flask application with JWT-based authentication, role-based access control, and a modern web UI.

## Features

✅ **JWT Authentication**
- User registration with password hashing (bcrypt)
- Secure login with JWT token generation
- Token verification and refresh
- Automatic token storage in localStorage

✅ **Role-Based Access Control (RBAC)**
- Three user roles: `user`, `admin`, `owner`
- Admin-only endpoints for user management
- Ownership-based authorization (users can only modify their own data, admins can modify all)

✅ **API Endpoints**
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login (returns JWT token)
- `POST /api/auth/verify` - Verify token validity
- `GET /api/users` - Get all users (requires authentication)
- `GET /api/users/<id>` - Get specific user (requires authentication)
- `PUT /api/users/<id>` - Update user (requires authentication & ownership)
- `PATCH /api/users/<id>` - Partially update user (requires authentication & ownership)
- `DELETE /api/users/<id>` - Delete user (requires authentication & ownership)
- `GET /api/admin/users` - Get all users with pagination (admin only)
- `PUT /api/admin/users/<id>/role` - Change user role (admin only)

✅ **Modern Web UI**
- Login/Register forms with tab switching
- User dashboard with search and filtering
- Edit user modal with validation
- User list with role indicators
- Admin controls for role management
- Responsive design

## Installation

### 1. Clone/Setup the Project

```bash
cd flask-user-api
```

### 2. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate  # On Windows
source venv/bin/activate  # On macOS/Linux
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Initialize Database

```bash
flask db upgrade
flask init-db
flask seed-db  # Optional: seed with sample data
```

### 5. Configure Environment (Optional)

Create a `.env` file in the project root:

```env
FLASK_ENV=development
JWT_SECRET_KEY=your-secret-key-change-in-production
```

### 6. Run the Application

```bash
python app.py
```

Access the application at: **http://localhost:5000**

## Authentication Flow

### Registration

1. User fills out registration form (name, email, age, password)
2. Password is hashed using bcrypt
3. New user created with `user` role by default
4. JWT token automatically generated and stored
5. User logged in immediately after registration

### Login

1. User enters email and password
2. Credentials verified against database
3. JWT token generated on success
4. Token stored in browser localStorage
5. Token sent in Authorization header for subsequent requests

### Token Structure

JWT tokens include:
- `user_id` - Unique user identifier
- `role` - User's role (user/admin/owner)
- `iat` - Issued at timestamp
- `exp` - Expiration time (24 hours by default)

### API Request Authentication

All protected endpoints require the `Authorization` header:

```
Authorization: Bearer <JWT_TOKEN>
```

Example using curl:

```bash
curl -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  http://localhost:5000/api/users
```

## User Roles

### User Role
- Can view own profile
- Can edit own profile
- Can delete own account
- Cannot access admin endpoints

### Admin Role
- Can view all users
- Can edit any user
- Can delete any user
- Can change user roles
- Access to `/api/admin/*` endpoints

### Owner Role
- Same as admin role
- Reserved for application owner

## Security Features

✅ **Password Security**
- Passwords hashed with bcrypt (random salt)
- Never stored as plain text
- Verification done in-memory

✅ **JWT Security**
- HS256 signing algorithm
- Token expiration (24 hours)
- Token verification on every protected request

✅ **Authorization**
- Route-level authentication checks
- Ownership verification for user modifications
- Role-based access control

✅ **Input Security**
- HTML escaping to prevent XSS
- Email format validation
- Data type validation

## Database Schema

### Users Table

| Column | Type | Constraints |
|--------|------|-------------|
| id | String(36) | PRIMARY KEY, UUID |
| name | String(100) | NOT NULL |
| email | String(120) | NOT NULL, UNIQUE |
| age | Integer | NOT NULL |
| password_hash | String(255) | NOT NULL |
| role | String(20) | NOT NULL, Default: 'user' |
| created_at | DateTime | Auto timestamp |
| updated_at | DateTime | Auto timestamp |

## API Examples

### Register a New User

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "age": 30,
    "password": "securepassword123"
  }'
```

Response:
```json
{
  "message": "User registered successfully",
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "John Doe",
    "email": "john@example.com",
    "age": 30,
    "role": "user"
  }
}
```

### Login

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

### Get All Users (Authenticated)

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:5000/api/users
```

### Update User Profile

```bash
curl -X PUT http://localhost:5000/api/users/550e8400-e29b-41d4-a716-446655440000 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "name": "John Updated",
    "email": "john.updated@example.com",
    "age": 31
  }'
```

### Change User Role (Admin Only)

```bash
curl -X PUT http://localhost:5000/api/admin/users/550e8400-e29b-41d4-a716-446655440000/role \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -d '{
    "role": "admin"
  }'
```

## File Structure

```
flask-user-api/
├── app.py                 # Main Flask application & API routes
├── models.py              # Database models (User)
├── auth.py                # JWT authentication utilities
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html         # Main HTML UI
├── static/
│   ├── style.css          # Stylesheet
│   └── script.js          # JavaScript (client-side logic)
├── migrations/
│   ├── env.py
│   ├── alembic.ini
│   └── versions/
│       ├── 7476085b783e_initial_migration_create_users_table.py
│       └── add_auth_fields.py
├── instance/
│   └── app.db             # SQLite database
└── README.md              # This file
```

## Troubleshooting

### Token Expired Error
- Tokens expire after 24 hours
- User needs to login again to get a new token
- Modify `JWT_EXPIRATION_HOURS` in `auth.py` to change expiration time

### Password Verification Failed
- Ensure bcrypt is installed: `pip install bcrypt`
- Check that password_hash column was migrated to database

### CORS Issues
- If accessing from a different domain, you may need to install Flask-CORS
- Add CORS headers to the Flask app

### Database Migration Issues
- Drop and recreate the database: `flask db downgrade` then `flask db upgrade`
- Or use `flask init-db` to reinitialize

## Configuration

Edit `auth.py` to customize:

```python
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24
```

## Testing

Test the API with sample users:

```bash
# Seed database with test data
flask seed-db

# Test login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'
```

## Future Enhancements

- [ ] Token refresh endpoint
- [ ] Email verification during registration
- [ ] Password reset functionality
- [ ] Two-factor authentication (2FA)
- [ ] API rate limiting
- [ ] Audit logging
- [ ] WebSocket real-time updates
- [ ] GraphQL API

## License

MIT License - Feel free to use this project for learning and development.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review the API examples
3. Check Flask and JWT documentation

---

**Built with Flask, SQLAlchemy, JWT, and bcrypt**
