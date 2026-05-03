# Security Monitoring System - CCTV AI Detection

A comprehensive AI-powered security monitoring system using YOLOv8 for real-time weapon and shoplifting detection with user authentication and MongoDB storage.

## 📋 Overview

This project integrates:

- **YOLOv8 Computer Vision**: Real-time object detection for weapons and shoplifting
- **React Frontend**: Modern UI with live camera feeds and alerts
- **Flask Backend**: WebSocket-based real-time frame processing
- **User Authentication**: Email/password registration and login with JWT tokens
- **MongoDB Database**: Persistent storage for user data
- **Docker Support**: Easy deployment with Docker Compose

## 🎯 Features

### Detection System

- ✅ Real-time weapon detection
- ✅ Shoplifting activity detection
- ✅ Multiple camera support via WebSocket
- ✅ Adjustable confidence thresholds
- ✅ Live inference metrics

### Authentication

- ✅ User registration with email validation
- ✅ Secure password hashing (bcrypt)
- ✅ JWT-based session management
- ✅ User profile display
- ✅ Persistent login via localStorage

### Dashboard

- ✅ Live camera feeds
- ✅ Real-time alerts
- ✅ Alert history
- ✅ Detection statistics
- ✅ System status monitoring

## 🗂️ Project Structure

```
.
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── auth.py               # JWT and password utilities
│   ├── database.py           # MongoDB connection
│   ├── routes_auth.py        # Auth API endpoints
│   ├── best.pt               # Weapon detection model
│   ├── shoplifting-best.pt   # Shoplifting detection model
│   ├── requirements.txt       # Python dependencies
│   ├── .env.example          # Environment template
│   ├── Dockerfile            # Docker configuration
│   └── README.md             # Backend documentation
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx           # Main app component
│   │   ├── main.tsx          # Entry point
│   │   ├── contexts/
│   │   │   ├── AuthContext.tsx    # Authentication state
│   │   │   └── DetectionContext.tsx
│   │   ├── pages/
│   │   │   ├── LoginPage.tsx      # Login form
│   │   │   ├── SignupPage.tsx     # Registration form
│   │   │   ├── Dashboard.tsx      # Main dashboard
│   │   │   ├── LiveCameras.tsx    # Camera feeds
│   │   │   └── AlertsPage.tsx     # Alert history
│   │   ├── components/
│   │   │   ├── Sidebar.tsx        # Navigation with user info
│   │   │   └── CameraCard.tsx
│   │   └── data/
│   │       └── mockData.ts
│   ├── package.json
│   ├── .env.example
│   ├── Dockerfile
│   └── README.md
│
├── AUTHENTICATION.md          # Auth setup guide
├── AUTH_IMPLEMENTATION.md    # Implementation details
├── AUTH_FLOW.md              # Auth flow diagrams
├── DOCKER_README.md          # Docker deployment
├── docker-compose.yml        # Docker Compose config
└── README.md                 # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- MongoDB (local or MongoDB Atlas)
- Git

### Backend Setup

1. **Install dependencies**

   ```bash
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1  # Windows
   source .venv/bin/activate      # macOS/Linux
   pip install -r requirements.txt
   ```

2. **Configure environment**

   ```bash
   cp .env.example .env
   # Edit .env with your MongoDB URI and settings
   ```

3. **Start backend server**
   ```bash
   python app.py
   ```
   Backend runs on `http://localhost:8000`

### Frontend Setup

1. **Install dependencies**

   ```bash
   cd frontend
   npm install
   ```

2. **Start development server**
   ```bash
   npm run dev
   ```
   Frontend runs on `http://localhost:5173`

### MongoDB Setup

**Local MongoDB**

```bash
# Windows: Download from https://www.mongodb.com/try/download/community
# macOS
brew install mongodb-community
brew services start mongodb-community

# Linux: Follow official documentation
```

**Or use MongoDB Atlas (cloud)**

- Visit https://www.mongodb.com/cloud/atlas
- Create free account and cluster
- Use connection string in `MONGODB_URI`

## 🔐 Authentication

### User Registration

1. Click "Sign up" on login page
2. Enter name, email, password (min 6 chars)
3. Account created automatically
4. Auto-login to dashboard

### User Login

1. Enter email and password
2. JWT token stored in browser
3. Automatic session persistence on page reload

### API Endpoints

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get user profile (requires token)
- `POST /api/auth/logout` - Logout user (requires token)

See [AUTHENTICATION.md](./AUTHENTICATION.md) for detailed documentation.

## 🎮 Usage

### Dashboard

- View total cameras, weapon alerts, and shoplifting alerts
- See detection statistics
- Monitor system status

### Live Cameras

- Stream live camera feeds
- View real-time detections
- Confidence scores and bounding boxes

### Alerts

- View alert history
- Filter by alert type
- Timestamp and camera information

## 🔧 Configuration

### Backend Environment Variables

```env
MONGODB_URI=mongodb://localhost:27017
SECRET_KEY=your-secret-key-change-in-production
ALERT_CONFIDENCE_THRESHOLD=0.7
FLASK_ENV=development
```

### Frontend Environment Variables

```env
VITE_API_URL=http://localhost:8000
```

## 📡 API Documentation

### Detection WebSocket Events

**Client emits `frame`**

```json
{
  "cameraId": "cam-001",
  "cameraName": "Main Entrance",
  "image": "data:image/jpeg;base64,..."
}
```

**Server emits `detection`**

```json
{
  "cameraId": "cam-001",
  "alertType": "weapon|shoplifting|no-threat",
  "timestamp": "2026-05-04T12:00:00Z",
  "detections": [
    {
      "x1": 100,
      "y1": 100,
      "x2": 200,
      "y2": 200,
      "confidence": 0.95,
      "classId": 0,
      "label": "person"
    }
  ],
  "inferenceTimeMs": 45.2
}
```

## 🐳 Docker Deployment

```bash
# Build and start all services
docker-compose up --build

# Stop services
docker-compose down
```

See [DOCKER_README.md](./DOCKER_README.md) for detailed Docker setup.

## 📚 Documentation

- [Authentication Setup](./AUTHENTICATION.md) - Complete auth guide
- [Auth Implementation Details](./AUTH_IMPLEMENTATION.md) - Technical overview
- [Authentication Flow](./AUTH_FLOW.md) - Data flow diagrams
- [Docker Deployment](./DOCKER_README.md) - Docker guide
- [Backend README](./backend/README.md) - Backend specific info
- [Frontend README](./frontend/README.md) - Frontend specific info

## 🧪 Testing

### Test Registration

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "name": "Test User"
  }'
```

### Test Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

## 🔒 Security Considerations

- ✅ Passwords hashed with bcrypt
- ✅ JWT tokens with 24-hour expiration
- ✅ CORS enabled for frontend access
- ✅ Input validation on all endpoints
- ✅ MongoDB unique email constraint
- ⚠️ Change `SECRET_KEY` for production
- ⚠️ Use HTTPS only in production
- ⚠️ Implement rate limiting for production
- ⚠️ Use secure cookie settings for production

## 📈 Future Enhancements

- [ ] Email verification on registration
- [ ] Password reset functionality
- [ ] Multi-factor authentication (MFA)
- [ ] OAuth/Social login (Google, GitHub)
- [ ] User roles and permissions
- [ ] Alert notifications (email, SMS)
- [ ] Video recording and playback
- [ ] Advanced analytics and reports
- [ ] Mobile app
- [ ] Multi-language support

## 🤝 Contributing

1. Create feature branch: `git checkout -b feature/amazing-feature`
2. Commit changes: `git commit -m 'Add amazing feature'`
3. Push to branch: `git push origin feature/amazing-feature`
4. Open Pull Request

## 📝 License

This project is licensed under the MIT License - see LICENSE file for details.

## 👨‍💻 Development Team

- **Backend**: Flask, Python, MongoDB
- **Frontend**: React, TypeScript, Tailwind CSS
- **Detection**: YOLOv8, OpenCV
- **Deployment**: Docker, Docker Compose

## ❓ Troubleshooting

### MongoDB Connection Error

- Ensure MongoDB is running
- Check `MONGODB_URI` in `.env`
- Verify network connectivity for MongoDB Atlas

### Frontend Cannot Connect to Backend

- Ensure backend is running on port 8000
- Check `VITE_API_URL` in frontend `.env`
- Verify CORS is enabled in backend

### Auth Token Issues

- Clear browser localStorage and login again
- Check that `SECRET_KEY` is consistent
- Verify token expiration (24 hours)

### Model Not Loading

- Ensure `best.pt` and `shoplifting-best.pt` exist in backend directory
- Check file permissions
- Verify CUDA availability if using GPU

## 📞 Support

For issues or questions:

1. Check documentation files
2. Review error logs in backend console
3. Check browser console for frontend errors
4. Verify MongoDB connection

## 📅 Version History

- **v1.0.0** (2026-05-04)
  - Initial release
  - User authentication system
  - YOLOv8 detection integration
  - Real-time WebSocket streaming
  - React-based dashboard

---

**Happy Secure Monitoring! 🛡️**
