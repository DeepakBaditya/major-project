# Docker Setup

This project is containerized using Docker for easy deployment.

## Prerequisites

- Docker installed on your system
- Docker Compose installed

## Quick Start

1. Clone the repository and navigate to the project directory

2. Build and run the application:

   ```bash
   docker-compose up --build
   ```

3. Access the application:
   - Frontend: http://localhost
   - Backend API: http://localhost:8000/health

## Services

- **frontend**: React/Vite application served via Nginx (port 80)
- **backend**: Python Flask-SocketIO server with YOLOv8 model (port 8000)

## Configuration

- Backend alert threshold can be set via `ALERT_CONFIDENCE_THRESHOLD` environment variable
- Default threshold: 0.7 (70% confidence required for weapon alerts)

## Development

For development, you can run the services individually:

```bash
# Backend only
docker-compose up backend

# Frontend only
docker-compose up frontend
```

## Volumes

- The `best.pt` model file is mounted as read-only volume for easy updates
