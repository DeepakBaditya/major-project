# Authentication Setup Guide

This guide explains how to set up and use the authentication system with MongoDB.

## Prerequisites

- Python 3.8+ (Backend)
- Node.js 16+ (Frontend)
- MongoDB (Local or MongoDB Atlas)

## MongoDB Setup

### Option 1: Local MongoDB

1. **Install MongoDB Community Edition**
   - Windows: https://docs.mongodb.com/manual/tutorial/install-mongodb-on-windows/
   - macOS: https://docs.mongodb.com/manual/tutorial/install-mongodb-on-macos/
   - Linux: https://docs.mongodb.com/manual/tutorial/install-mongodb-on-ubuntu/

2. **Start MongoDB**

   ```powershell
   # Windows
   mongod

   # macOS/Linux
   brew services start mongodb-community
   ```

### Option 2: MongoDB Atlas (Cloud)

1. Go to https://www.mongodb.com/cloud/atlas
2. Create a free account
3. Create a cluster
4. Get your connection string: `mongodb+srv://<username>:<password>@<cluster>.mongodb.net/<dbname>`

## Backend Setup

1. **Install Backend Dependencies**

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**

   ```powershell
   # Copy the example file
   cp .env.example .env

   # Edit .env file with your settings
   ```

   Required variables:
   - `MONGODB_URI`: Your MongoDB connection string
   - `SECRET_KEY`: Change this to a secure random string for production
   - `ALERT_CONFIDENCE_THRESHOLD`: Detection confidence threshold (0.0-1.0)

3. **Start Backend Server**

   ```powershell
   python app.py
   ```

   The server will start at `http://localhost:8000`

## Frontend Setup

1. **Install Frontend Dependencies**

   ```powershell
   cd frontend
   npm install
   ```

2. **Configure Environment Variables**

   ```powershell
   # Create .env file
   # Copy from .env.example if exists
   ```

   Add or update:

   ```
   VITE_API_URL=http://localhost:8000
   ```

3. **Start Frontend Development Server**

   ```powershell
   npm run dev
   ```

   The app will run at `http://localhost:5173`

## API Endpoints

### Authentication Endpoints

All requests should include:

- `Content-Type: application/json`

### 1. User Registration

```
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123",
  "name": "John Doe"
}

Response (201 Created):
{
  "message": "User registered successfully",
  "user": {
    "id": "user_id",
    "email": "user@example.com",
    "name": "John Doe"
  },
  "access_token": "jwt_token_here"
}
```

### 2. User Login

```
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}

Response (200 OK):
{
  "message": "Login successful",
  "user": {
    "id": "user_id",
    "email": "user@example.com",
    "name": "John Doe"
  },
  "access_token": "jwt_token_here"
}
```

### 3. Get User Profile

```
GET /api/auth/me
Authorization: Bearer <access_token>

Response (200 OK):
{
  "user": {
    "id": "user_id",
    "email": "user@example.com",
    "name": "John Doe",
    "created_at": "2026-05-04T12:00:00"
  }
}
```

### 4. Logout

```
POST /api/auth/logout
Authorization: Bearer <access_token>

Response (200 OK):
{
  "message": "Logout successful"
}
```

## Database Structure

### Users Collection

```javascript
{
  _id: ObjectId,
  email: String (unique),
  password: String (hashed with bcrypt),
  name: String,
  created_at: Date,
  is_active: Boolean
}
```

## Frontend Usage

### Using Authentication Context

```typescript
import { useAuth } from '../contexts/AuthContext';

function MyComponent() {
  const { isAuthenticated, user, register, login, logout, error } = useAuth();

  // Check if user is authenticated
  if (!isAuthenticated) {
    return <div>Please login</div>;
  }

  // Register new user
  const handleRegister = async () => {
    try {
      await register('user@example.com', 'password123', 'John Doe');
      // User is now logged in
    } catch (err) {
      console.error('Registration failed:', err);
    }
  };

  // Login existing user
  const handleLogin = async () => {
    try {
      await login('user@example.com', 'password123');
      // User is now logged in
    } catch (err) {
      console.error('Login failed:', err);
    }
  };

  // Logout user
  const handleLogout = () => {
    logout();
    // Token and user data are cleared
  };

  // Access user data
  return (
    <div>
      Welcome, {user?.name}!
      <button onClick={handleLogout}>Logout</button>
    </div>
  );
}
```

## Security Notes

1. **JWT Token Storage**: Tokens are stored in `localStorage`. For production apps, consider using secure cookies.

2. **Password Hashing**: Passwords are hashed using bcrypt with salt rounds = 10.

3. **Token Expiration**: Access tokens expire after 24 hours.

4. **Secret Key**: In production, use a strong secret key and environment variables.

5. **HTTPS**: Always use HTTPS in production to protect tokens in transit.

## Troubleshooting

### Connection Error: "Failed to connect to MongoDB"

- Ensure MongoDB is running (`mongod` command)
- Check your `MONGODB_URI` environment variable
- For MongoDB Atlas, ensure your IP is whitelisted

### "Invalid token" Error

- Token has expired (get a new one by logging in again)
- Token was tampered with
- Check that `SECRET_KEY` is the same on backend

### "Email already registered" Error

- The email is already in the database
- Use a different email for registration

### CORS Errors

- Ensure backend CORS is configured properly
- Check that frontend URL is allowed

## Production Deployment

1. Set `FLASK_ENV=production` in backend
2. Use a strong `SECRET_KEY` (generate with: `python -c "import secrets; print(secrets.token_urlsafe(32))"`)
3. Use environment variables for all sensitive data
4. Use MongoDB Atlas or a managed MongoDB service
5. Use HTTPS only
6. Store tokens securely (consider httpOnly cookies)
7. Implement rate limiting for auth endpoints
8. Add CSRF protection

## Additional Features (Future Enhancements)

- Email verification
- Password reset
- Multi-factor authentication (MFA)
- OAuth/Social login
- Account deactivation
- Session management
- Audit logging
