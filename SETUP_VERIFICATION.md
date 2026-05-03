# Setup Verification Checklist

Use this checklist to ensure the authentication system is properly configured before running the application.

## Backend Setup

### Prerequisites

- [ ] Python 3.8 or higher installed
- [ ] MongoDB installed locally OR MongoDB Atlas account created
- [ ] Virtual environment created: `python -m venv .venv`
- [ ] Virtual environment activated: `.\.venv\Scripts\Activate.ps1`

### Dependencies

- [ ] All Python packages installed: `pip install -r requirements.txt`
- [ ] Verify installations:
  ```bash
  pip list | findstr "Flask pymongo bcrypt PyJWT"
  ```

### Configuration

- [ ] `.env` file created in backend folder
- [ ] `MONGODB_URI` set correctly:
  - Local: `mongodb://localhost:27017`
  - Atlas: `mongodb+srv://username:password@cluster.mongodb.net/db`
- [ ] `SECRET_KEY` set to a secure value (at least 32 characters)
- [ ] `ALERT_CONFIDENCE_THRESHOLD` set (default: 0.7)
- [ ] **Important**: `.env` file added to `.gitignore` (do not commit!)

### MongoDB

- [ ] MongoDB server running:
  - Local: Run `mongod` command
  - Atlas: Connection string verified
- [ ] Test connection:
  ```bash
  mongosh "YOUR_MONGODB_URI"
  ```

### Application Files

- [ ] `database.py` exists and contains MongoDB connection logic
- [ ] `auth.py` exists with bcrypt and JWT functions
- [ ] `routes_auth.py` exists with auth endpoints
- [ ] `app.py` updated with auth blueprint registration
- [ ] `best.pt` and `shoplifting-best.pt` model files exist

### Backend Startup Test

- [ ] Run backend: `python app.py`
- [ ] Verify output shows:
  - ✓ Connected to MongoDB
  - ✓ Loading YOLO models
  - ✓ Database indexes initialized
  - ✓ Running on 0.0.0.0:8000
- [ ] No errors in console

### API Endpoints Test

- [ ] Test health endpoint: `curl http://localhost:8000/health`
- [ ] Should return: `{"status": "ok", "model_loaded": true, "device": "cpu|cuda"}`

---

## Frontend Setup

### Prerequisites

- [ ] Node.js 16 or higher installed
- [ ] npm installed and working

### Dependencies

- [ ] `node_modules` created: `npm install`
- [ ] No dependency errors

### Configuration

- [ ] `.env` file created in frontend folder (optional but recommended)
- [ ] `VITE_API_URL` set to backend URL:
  ```
  VITE_API_URL=http://localhost:8000
  ```
- [ ] **Important**: `.env` file added to `.gitignore`

### TypeScript Compilation

- [ ] No TypeScript errors: `npm run typecheck`
- [ ] Components import correctly

### Frontend Startup Test

- [ ] Run frontend: `npm run dev`
- [ ] Verify output shows:
  - ✓ Local: http://localhost:5173 (or similar)
  - ✓ No compilation errors
  - ✓ Vite dev server running

---

## Integration Test

### Cross-Service Communication

- [ ] Backend running on `http://localhost:8000`
- [ ] Frontend running on `http://localhost:5173`
- [ ] Open frontend in browser (http://localhost:5173)

### Authentication Flow Test

#### 1. Registration Test

- [ ] Click "Sign up" link on login page
- [ ] Enter test data:
  - Name: Test User
  - Email: test@example.com (or unique email)
  - Password: TestPassword123
  - Confirm Password: TestPassword123
- [ ] Click "Create Account"
- [ ] **Expected**: Auto-redirect to Dashboard
- [ ] **Verify**:
  - Sidebar shows user name and email
  - No error messages
  - localStorage contains `access_token` and `user`

#### 2. Logout Test

- [ ] Click "Logout" button in sidebar
- [ ] **Expected**: Redirect to login page
- [ ] **Verify**: localStorage cleared

#### 3. Login Test

- [ ] Use registered email and password
- [ ] Click "Sign In"
- [ ] **Expected**: Auto-redirect to Dashboard
- [ ] **Verify**: User info displays in sidebar

#### 4. Session Persistence Test

- [ ] Login to dashboard
- [ ] Refresh page (F5)
- [ ] **Expected**: Stay on dashboard, still logged in
- [ ] **Verify**: User info still displayed

#### 5. Invalid Credentials Test

- [ ] Try login with wrong password
- [ ] **Expected**: Error message: "Invalid email or password"
- [ ] Try with non-existent email
- [ ] **Expected**: Same error message

#### 6. Validation Test

- [ ] Try signup with password < 6 chars
- [ ] **Expected**: Error: "Password must be at least 6 characters"
- [ ] Try signup with mismatched passwords
- [ ] **Expected**: Error: "Passwords do not match"
- [ ] Try signup with invalid email format
- [ ] **Expected**: Error: "Please enter a valid email address"

#### 7. Duplicate Registration Test

- [ ] Try registering with same email twice
- [ ] **Expected**: Error: "Email already registered"

---

## Database Verification

### MongoDB Data Structure

- [ ] Connect to MongoDB (local or Atlas)
- [ ] List databases: `show dbs`
- [ ] Use database: `use security_system`
- [ ] View users collection: `db.users.find().pretty()`
- [ ] Verify user fields:
  - `_id`: ObjectId
  - `email`: string (unique)
  - `password`: bcrypt hash (starts with $2b$)
  - `name`: string
  - `created_at`: ISODate
  - `is_active`: boolean

### Index Verification

- [ ] Check indexes: `db.users.getIndexes()`
- [ ] Should have unique index on `email` field

---

## Security Verification

### Password Security

- [ ] Passwords are hashed (not plain text in DB)
- [ ] Bcrypt hashes start with `$2b$`
- [ ] Test bcrypt verification works

### Token Security

- [ ] Decode JWT token at https://jwt.io (development only)
- [ ] Token contains:
  - `user_id`: user's MongoDB ID
  - `email`: user's email
  - `exp`: expiration timestamp (24 hours from issue)
  - `iat`: issued at timestamp
- [ ] Token changes on each login

### Environment Security

- [ ] `.env` file not visible in browser
- [ ] `SECRET_KEY` is not exposed in frontend
- [ ] Database URI not exposed in frontend
- [ ] `.env` added to `.gitignore`

---

## Performance Check

### Startup Time

- [ ] Backend starts in < 5 seconds
- [ ] Frontend compiles in < 10 seconds
- [ ] MongoDB connects within 2 seconds

### Response Times

- [ ] Registration: < 500ms
- [ ] Login: < 300ms
- [ ] Get profile: < 100ms

### Error Handling

- [ ] Network errors handled gracefully
- [ ] Invalid data shows user-friendly messages
- [ ] No JavaScript errors in console (except CORS if expected)

---

## File Structure Verification

```
backend/
  ├── app.py ✓
  ├── auth.py ✓
  ├── database.py ✓
  ├── routes_auth.py ✓
  ├── requirements.txt ✓ (updated)
  ├── .env ✓ (created, not committed)
  ├── .env.example ✓
  ├── best.pt ✓
  ├── shoplifting-best.pt ✓
  └── .venv/ ✓

frontend/
  ├── src/
  │   ├── App.tsx ✓ (updated)
  │   ├── contexts/
  │   │   └── AuthContext.tsx ✓ (updated)
  │   ├── pages/
  │   │   ├── LoginPage.tsx ✓ (updated)
  │   │   ├── SignupPage.tsx ✓ (new)
  │   │   └── Dashboard.tsx ✓
  │   └── components/
  │       └── Sidebar.tsx ✓ (updated)
  ├── package.json ✓
  ├── .env ✓ (optional)
  ├── .env.example ✓
  └── node_modules/ ✓

Documentation/
  ├── README.md ✓
  ├── AUTHENTICATION.md ✓
  ├── AUTH_IMPLEMENTATION.md ✓
  ├── AUTH_FLOW.md ✓
  └── SETUP_VERIFICATION.md ✓ (this file)
```

---

## Troubleshooting

### If You Encounter Issues

1. **"Failed to connect to MongoDB"**
   - [ ] Ensure `mongod` is running (local setup)
   - [ ] Check `MONGODB_URI` syntax
   - [ ] Verify network connectivity for Atlas

2. **"Module not found" errors**
   - [ ] Run `pip install -r requirements.txt` again
   - [ ] Check virtual environment is activated
   - [ ] Delete `.venv` and recreate if needed

3. **CORS errors in frontend**
   - [ ] Ensure backend is running
   - [ ] Check backend CORS is enabled (should be)
   - [ ] Check `VITE_API_URL` is correct

4. **Token not persisting after refresh**
   - [ ] Check browser allows localStorage
   - [ ] Clear localStorage and login again
   - [ ] Check browser privacy/incognito mode

5. **Password hash not working**
   - [ ] Ensure bcrypt is installed: `pip show bcrypt`
   - [ ] Reinstall if needed: `pip install --upgrade bcrypt`

6. **Model loading issues**
   - [ ] Verify `.pt` files exist in backend directory
   - [ ] Check file permissions
   - [ ] Ensure disk space is available

---

## Final Verification

- [ ] All checks above are marked with ✓
- [ ] No errors in backend console
- [ ] No errors in frontend console
- [ ] Can register new user
- [ ] Can login with registered user
- [ ] Session persists after page refresh
- [ ] Can logout successfully
- [ ] User data visible in sidebar
- [ ] MongoDB contains user record

---

## Ready for Development!

If all checks are marked, your authentication system is ready for development!

### Next Steps

1. Test the detection system with camera feeds
2. Build additional features on top of auth
3. Implement email verification (optional)
4. Add password reset functionality (optional)
5. Prepare for production deployment

---

## Support

If you encounter any issues:

1. Check the troubleshooting section above
2. Review [AUTHENTICATION.md](./AUTHENTICATION.md)
3. Check [AUTH_FLOW.md](./AUTH_FLOW.md) for data flow diagrams
4. Review console logs for detailed error messages
5. Verify all files were created correctly

**Happy coding! 🚀**
