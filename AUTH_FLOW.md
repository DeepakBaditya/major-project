# Authentication Flow Guide

## User Registration Flow

```
Frontend (SignupPage)
    ↓
User enters: email, password, name, confirm password
    ↓
Validation: Email format, password >= 6 chars, passwords match
    ↓
POST /api/auth/register
    ↓
Backend (routes_auth.register())
    ├─ Validate input
    ├─ Check if email exists (duplicate prevention)
    ├─ Hash password with bcrypt
    ├─ Store user in MongoDB
    ├─ Generate JWT token
    └─ Return user data + token
    ↓
Frontend AuthContext
    ├─ Store token in localStorage
    ├─ Store user data in state
    ├─ Set isAuthenticated = true
    └─ Auto-redirect to Dashboard
```

## User Login Flow

```
Frontend (LoginPage)
    ↓
User enters: email, password
    ↓
Validation: Both fields required
    ↓
POST /api/auth/login
    ↓
Backend (routes_auth.login())
    ├─ Validate input
    ├─ Find user by email in MongoDB
    ├─ Verify password with bcrypt
    ├─ Check if account is active
    ├─ Generate JWT token
    └─ Return user data + token
    ↓
Frontend AuthContext
    ├─ Store token in localStorage
    ├─ Store user data in state
    ├─ Set isAuthenticated = true
    └─ Auto-redirect to Dashboard
```

## Protected Route Access Flow

```
Frontend Dashboard/Page
    ↓
useAuth() hook
    ↓
Check isAuthenticated in AuthContext
    ├─ True → Render page with user data
    └─ False → Show LoginPage

GET /api/auth/me (to fetch user profile)
    ↓
Request includes: Authorization: Bearer <token>
    ↓
Backend (@token_required decorator)
    ├─ Extract token from Authorization header
    ├─ Verify JWT signature
    ├─ Check token expiration
    ├─ Set request.user_id and request.email
    └─ Call route handler
    ↓
get_profile() - Fetch user from MongoDB
    └─ Return user data
```

## Logout Flow

```
Frontend Sidebar (Logout Button)
    ↓
Click logout
    ↓
AuthContext.logout()
    ├─ Remove token from localStorage
    ├─ Clear user data from state
    ├─ Set isAuthenticated = false
    └─ Redirect to LoginPage

(Optional) POST /api/auth/logout
    └─ Backend invalidates session (currently not used, token invalidation is client-side)
```

## Session Persistence Flow

```
Page Reload
    ↓
App.tsx mounted
    ↓
AuthContext useEffect (on mount)
    ├─ Check if token exists in localStorage
    ├─ If token found:
    │   ├─ Set isAuthenticated = true
    │   ├─ Parse and set user data
    │   └─ Show Dashboard
    └─ If no token:
        └─ Show LoginPage
```

## Error Handling Flows

### Registration Errors

```
POST /api/auth/register
    ↓
Backend validation fails
    ├─ Missing email/password/name → 400 Bad Request
    ├─ Invalid email format → 400 Bad Request
    ├─ Password < 6 chars → 400 Bad Request
    ├─ Email already registered → 409 Conflict
    └─ Database error → 500 Server Error
    ↓
Frontend receives error response
    ↓
AuthContext.error = error message
    ↓
SignupPage displays error in alert box
    ↓
User can retry or correct input
```

### Login Errors

```
POST /api/auth/login
    ↓
Backend validation fails
    ├─ Missing email/password → 400 Bad Request
    ├─ Email not found → 401 Unauthorized
    ├─ Password incorrect → 401 Unauthorized
    ├─ Account disabled → 403 Forbidden
    └─ Database error → 500 Server Error
    ↓
Frontend receives error response
    ↓
AuthContext.error = error message
    ↓
LoginPage displays error in alert box
    ↓
User can retry with correct credentials
```

## Token-Protected Request Flow

```
Frontend needs to call authenticated API
    ↓
Get token from localStorage
    ↓
Make request with header:
Authorization: Bearer <token>
    ↓
Backend (@token_required decorator)
    ├─ Extract token from header
    ├─ Decode JWT signature
    ├─ Check expiration
    ├─ If valid:
    │   └─ Allow request to proceed
    └─ If invalid/expired:
        └─ Return 401 with "Invalid or expired token"
    ↓
Frontend handles 401
    ├─ Clear auth data
    ├─ Redirect to LoginPage
    └─ User needs to login again
```

## State Management

### AuthContext State

```typescript
interface AuthContextType {
  isAuthenticated: boolean; // true if logged in
  user: User | null; // Current user: { id, email, name }
  loading: boolean; // Initial auth check in progress
  error: string | null; // Last error message

  register: (email, password, name) => Promise<void>;
  login: (email, password) => Promise<void>;
  logout: () => void;
}
```

### User Object

```typescript
interface User {
  id: string; // MongoDB ObjectId as string
  email: string; // User's email
  name: string; // User's full name
}
```

## JWT Token Structure

```
Header:
{
  "alg": "HS256",
  "typ": "JWT"
}

Payload:
{
  "user_id": "507f1f77bcf86cd799439011",
  "email": "user@example.com",
  "exp": 1714867200,              // Expires in 24 hours
  "iat": 1714780800               // Issued at
}

Signature:
HMACSHA256(base64UrlEncode(header) + "." + base64UrlEncode(payload), SECRET_KEY)
```

## Password Hashing

```
User Input: "myPassword123"
    ↓
bcrypt.hashpw() with salt rounds = 10
    ↓
Stored Hash: $2b$10$N9qo8uLOickgx2ZMRZoMye...

On Login:
    ↓
User Input: "myPassword123"
    ↓
bcrypt.checkpw(input, stored_hash)
    ├─ Match → Login successful
    └─ No match → Login failed
```

## Database Operations

### Create User (Registration)

```javascript
// MongoDB
db.users.insertOne({
  email: "user@example.com",
  password: "$2b$10$...", // hashed
  name: "John Doe",
  created_at: ISODate("2026-05-04T..."),
  is_active: true,
});
```

### Find User (Login)

```javascript
db.users.findOne({
  email: "user@example.com",
});
```

### Update User (Future Enhancement)

```javascript
db.users.updateOne(
  { _id: ObjectId("...") },
  {
    $set: {
      /* updated fields */
    },
  },
);
```

## Common Issues & Solutions

### Issue: "Email already registered"

**Solution**: Use a different email or login with existing account

### Issue: "Invalid or expired token"

**Solution**: Login again to get a new token

### Issue: Cannot connect to MongoDB

**Solution**:

- Check MongoDB is running (`mongod`)
- Verify `MONGODB_URI` in `.env`
- Check network connectivity for MongoDB Atlas

### Issue: CORS error

**Solution**: Ensure backend has CORS enabled and frontend URL is allowed

### Issue: Token not persisting after page reload

**Solution**: Clear localStorage and login again, or check browser privacy settings

## Development Tips

1. **Testing Registration**
   - Use unique emails each time (add timestamp if needed)
   - Test password validation (< 6 chars should fail)
   - Test duplicate email prevention

2. **Testing Login**
   - Use registered email
   - Test with wrong password
   - Test case sensitivity (emails should be case-insensitive)

3. **Debugging Auth Issues**
   - Check browser DevTools → Application → localStorage
   - Check browser Console for errors
   - Check backend logs for 500 errors
   - Verify MongoDB connection with `mongosh`

4. **Token Debugging**
   - Decode JWT at https://jwt.io (for development only)
   - Check token expiration time
   - Verify token in Authorization header format

## Next Implementation Steps

To add more features:

1. **Add Password Reset**
   - POST /api/auth/forgot-password
   - POST /api/auth/reset-password

2. **Add Email Verification**
   - Add `verified` field to user
   - Send verification email on signup

3. **Add User Profile Update**
   - PUT /api/auth/profile
   - Allow name/email change

4. **Add Admin Features**
   - Add `role` field to user
   - Create admin-only endpoints

5. **Add Multi-Device Support**
   - Create sessions collection
   - Support multiple tokens per user
