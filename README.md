# 🎯 Website Visit Counter - Docker Architecture

## What is this?
A professional web application that counts website visits using Flask + Redis + Docker. Perfect for job interviews!

## ✨ Features
- Simple visit counter
- Redis database for data storage
- Docker containerization
- Health check endpoint
- Clean interface

## 🐳 Docker Architecture
Based on the [Docker Compose tutorial](https://meghasharmaa704.medium.com/deploy-basic-python-web-application-with-docker-compose-3ee249067ee1), this app uses:
- **Flask** - Python web framework
- **Redis** - In-memory database
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration

## 🚀 How to run with Docker?

### 1. Install Docker
Make sure you have Docker and Docker Compose installed:
```bash
docker --version
docker-compose --version
```

### 2. Build and run with Docker Compose
```bash
# Build and start all services
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

### 3. Open your browser
Open your browser at: **http://localhost:8000**

### 4. Stop the application
```bash
docker-compose down
```

## 🚀 How to run locally (without Docker)?

### 1. Install Python
```bash
python3 --version
```

### 2. Install dependencies
```bash
pip3 install -r requirements.txt
```

### 3. Install Redis
```bash
# macOS
brew install redis
redis-server

# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis
```

### 4. Run the app
```bash
python3 main.py
```

## 📁 File structure
```
pyton app/
├── main.py              # Main Flask application
├── requirements.txt     # Python dependencies
├── Dockerfile          # Docker image definition
├── docker-compose.yml  # Multi-container orchestration
├── .dockerignore       # Docker build exclusions
└── README.md           # This file
```

## 🔧 How it works?

### Home page (/)
- Counts new visits using Redis
- Shows total visit count
- Shows visitor info
- Displays Docker architecture info

### Reset endpoint (/reset)
- Resets the counter in Redis
- Clears visit records
- Shows success page

### Health check (/health)
- Checks Redis connection
- Returns service status

## 💾 Where is data stored?
Data is stored in **Redis** (in-memory database):
- `total_visits` - Counter key
- `visits` - List of recent visits
- Data persists in Docker volume

## 🐳 Docker Services

### Web Service
- **Port**: 8000
- **Dependencies**: Redis
- **Volumes**: Code mounted for development
- **Environment**: Redis connection settings

### Redis Service
- **Port**: 6379
- **Image**: redis:alpine
- **Volumes**: Persistent data storage
- **Restart**: Automatic restart policy

## 🎨 How to customize?
- Edit CSS in `main.py`
- Modify Redis data structure
- Add new endpoints
- Change Docker configuration

## 🐛 Troubleshooting

### Docker issues
- **Port already in use**: Change ports in `docker-compose.yml`
- **Build fails**: Check Dockerfile and requirements.txt
- **Redis connection fails**: Wait for Redis service to start

### Local development
- **Redis not found**: Install and start Redis server
- **Port conflicts**: Change port in `main.py`

## 📚 What we learned?
- **Flask** - Python web framework
- **Redis** - In-memory database
- **Docker** - Containerization
- **Docker Compose** - Multi-service orchestration
- **Microservices** - Service separation
- **Environment variables** - Configuration management

## 🎯 Interview tips
1. **Explain the architecture**: "Flask + Redis + Docker with microservices"
2. **Show Docker knowledge**: "Containerized app with Redis database"
3. **Explain benefits**: "Scalable, portable, and production-ready"
4. **Show understanding**: "Redis for fast data access, Docker for deployment"

## 🚀 How to expand?
- Add PostgreSQL for persistent data
- Add Nginx as reverse proxy
- Add monitoring (Prometheus/Grafana)
- Add CI/CD pipeline
- Add Kubernetes deployment
- Add load balancing

## 🔍 Useful Docker commands
```bash
# View logs
docker-compose logs web
docker-compose logs redis

# Access Redis CLI
docker-compose exec redis redis-cli

# Rebuild specific service
docker-compose up --build web

# View running containers
docker-compose ps

# Stop and remove everything
docker-compose down -v
```

**Good luck in your interview! 🎉**
