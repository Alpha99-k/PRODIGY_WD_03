# Quick Start Guide - JWT Authentication

## ⚡ 5-Minute Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Apply Database Migration
```bash
flask db upgrade
```

### 3. Initialize Database
```bash
flask init-db
```

### 4. (Optional) Seed Sample Data
```bash
flask seed-db
```

### 5. Run the Application
```bash
python app.py
```

Access at: **http://localhost:5000**

---

## 🔐 First Time Usage

### Option A: Register a New Account
1. Go to http://localhost:5000
2. Click **"Register"** tab
3. Enter: Name, Email, Age, Password
4. Click **"Register"**
5. ✅ You're logged in!

### Option B: Use Seeded Test Account
If you ran `flask seed-db`, test accounts are available.
Check database or logs for credentials.

---

## 📝 Default Test Credentials (After Seed)

If database was seeded with `flask seed-db`:
- Multiple test users are created with hashed passwords
- You can view them in the database browser
- Use email + "password" as password (default Faker pattern)

---

## 🎯 What You Can Do

### As Regular User:
✅ Register & Login  
✅ View profile  
✅ Edit own profile  
✅ Delete own account  
✅ View other users  
❌ Cannot modify other users  

### As Admin User:
✅ All user permissions  
✅ Edit any user  
✅ Delete any user  
✅ Change user roles  
✅ Access `/api/admin/users`  

---

## 🧪 Quick API Tests

### Test Login (Get Token)
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password123"}'
```

Copy the `token` from response.

### Test Get Users (With Token)
```bash
curl -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  http://localhost:5000/api/users
```

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `auth.py` | JWT token generation & verification |
| `models.py` | User model with password & role |
| `app.py` | API routes & business logic |
| `static/script.js` | Login/auth UI logic |
| `templates/index.html` | Auth forms & main UI |

---

## 🔧 Configuration

### Change JWT Expiration
Edit `auth.py`:
```python
JWT_EXPIRATION_HOURS = 24  # Change this value
```

### Change Secret Key (IMPORTANT FOR PRODUCTION)
Edit `auth.py` or set environment variable:
```python
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'YOUR_STRONG_SECRET_KEY_HERE')
```

---

## 🐛 Troubleshooting

### "No module named bcrypt"
```bash
pip install bcrypt
```

### "No module named jwt"
```bash
pip install PyJWT
```

### Database errors
```bash
# Reset and reinit database
flask db downgrade
flask db upgrade
flask init-db
```

### Token errors
1. Token expired? → Login again
2. Invalid token? → Copy entire token (no spaces)
3. Token not sent? → Check `Authorization: Bearer` format

---

## 📚 Learn More

- **API Docs:** See [API_ENDPOINTS.md](API_ENDPOINTS.md)
- **Auth Details:** See [AUTH_README.md](AUTH_README.md)
- **Implementation:** See [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)

---

## ✨ Features Implemented

✅ User Registration with Password Hashing  
✅ JWT Token Generation & Verification  
✅ Role-Based Access Control (User/Admin/Owner)  
✅ Protected API Routes  
✅ Ownership-Based Authorization  
✅ Modern Web UI with Auth Forms  
✅ Token Storage in LocalStorage  
✅ Admin User Management  
✅ Password Security with Bcrypt  
✅ Comprehensive Error Handling  

---

## 🚀 Next Steps

1. **Explore the UI** - Register, login, create users
2. **Test the API** - Use cURL or Postman
3. **Check Docs** - Read detailed documentation
4. **Customize** - Modify config and styles
5. **Deploy** - Follow deployment guidelines in AUTH_README.md

---

## 📞 Support

### Common Issues & Solutions:

**Q: Why can't I login?**  
A: Check email and password are correct. Use UI to register if unsure.

**Q: Token says expired**  
A: Tokens last 24 hours. Login again to get new token.

**Q: Why can't I edit other users?**  
A: Only admins can edit other users. Users can only edit themselves.

**Q: How to create admin user?**  
A: Login as admin, go to user card, click "Change Role" (admin button)

**Q: Database locked error?**  
A: Close other connections and try `flask db downgrade && flask db upgrade`

---

## 🎓 Learning Path

1. **Basics** - Register & login in the UI
2. **API** - Test endpoints with cURL
3. **Auth** - Understand JWT token flow
4. **Admin** - Try admin features with promoted user
5. **Code** - Review implementation in `auth.py`

---

**Ready to go?** Start the app with `python app.py` and visit http://localhost:5000

Happy coding! 🚀
