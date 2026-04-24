# Installation Guide

This guide will help you set up the AI-Based Attendance System on your local machine or server.

## 📋 System Requirements

### Minimum Requirements
- **Operating System**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 18.04+)
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 10GB free space
- **Processor**: Dual-core CPU, quad-core recommended

### Software Requirements
- **Docker**: 20.10+ and Docker Compose 2.0+
- **Python**: 3.9+ (for local development)
- **Node.js**: 18+ (for local development)
- **PostgreSQL**: 15+ (if not using Docker)
- **Git**: For cloning the repository

## 🐳 Docker Installation (Recommended)

### Step 1: Install Docker

#### Windows
1. Download Docker Desktop from [docker.com](https://www.docker.com/products/docker-desktop)
2. Run the installer and follow the setup wizard
3. Restart your computer when prompted
4. Verify installation: `docker --version`

#### macOS
1. Download Docker Desktop from [docker.com](https://www.docker.com/products/docker-desktop)
2. Drag Docker to Applications folder
3. Launch Docker Desktop
4. Verify installation: `docker --version`

#### Linux (Ubuntu/Debian)
```bash
# Update package index
sudo apt update

# Install required packages
sudo apt install apt-transport-https ca-certificates curl gnupg lsb-release

# Add Docker's official GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add user to docker group (optional, avoids sudo)
sudo usermod -aG docker $USER

# Verify installation
docker --version
docker-compose --version
```

### Step 2: Clone and Setup the Project

```bash
# Clone the repository
git clone <repository-url>
cd ai-attendance-system

# Verify project structure
ls -la
```

### Step 3: Start the Application

```bash
# Build and start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs (optional)
docker-compose logs -f
```

### Step 4: Verify Installation

Open your web browser and navigate to:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 💻 Local Development Setup

### Backend Setup

#### Step 1: Install Python Dependencies
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### Step 2: Setup Database
```bash
# Install PostgreSQL (if not already installed)
# Ubuntu/Debian:
sudo apt install postgresql postgresql-contrib

# macOS (with Homebrew):
brew install postgresql

# Create database
sudo -u postgres createdb attendance_db

# Create user (optional)
sudo -u postgres createuser --interactive
```

#### Step 3: Configure Environment
```bash
# Create .env file
cp .env.example .env

# Edit .env with your configuration
nano .env
```

Example `.env` file:
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/attendance_db
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-very-secret-key-change-this-in-production
UPLOAD_DIR=./uploads
```

#### Step 4: Start Backend Server
```bash
# Run database migrations (if using Alembic)
alembic upgrade head

# Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

#### Step 1: Install Node.js Dependencies
```bash
cd frontend

# Install dependencies
npm install

# Alternative: Using yarn
yarn install
```

#### Step 2: Configure Environment
```bash
# Create .env file
echo "REACT_APP_API_URL=http://localhost:8000" > .env

# For production
echo "REACT_APP_API_URL=https://your-domain.com" > .env.production
```

#### Step 3: Start Frontend Server
```bash
# Development server
npm start

# Alternative: Using yarn
yarn start
```

## 🔧 Configuration Details

### Database Configuration

#### PostgreSQL Setup
```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create database
CREATE DATABASE attendance_db;

-- Create user (optional)
CREATE USER attendance_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE attendance_db TO attendance_user;

-- Connect to database
\c attendance_db;

-- Verify tables (after first run)
\dt
```

#### Redis Setup (Optional)
```bash
# Ubuntu/Debian
sudo apt install redis-server

# macOS
brew install redis

# Start Redis
sudo systemctl start redis  # Linux
brew services start redis   # macOS

# Test Redis
redis-cli ping
```

### Environment Variables

#### Backend Environment Variables
```env
# Database
DATABASE_URL=postgresql://username:password@localhost:5432/attendance_db

# Redis (optional)
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here-min-32-characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# File Storage
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760  # 10MB

# Development
DEBUG=true
LOG_LEVEL=INFO
```

#### Frontend Environment Variables
```env
# API Configuration
REACT_APP_API_URL=http://localhost:8000

# WebSocket
REACT_APP_WS_URL=ws://localhost:8000/ws

# Features
REACT_APP_ENABLE_ANALYTICS=true
REACT_APP_ENABLE_EXPORT=true
```

## 🧪 Testing the Installation

### Backend Tests
```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest test_auth.py
```

### Frontend Tests
```bash
cd frontend

# Run tests
npm test

# Run tests with coverage
npm test -- --coverage

# Run tests in watch mode
npm test -- --watch
```

### Manual Testing

#### 1. Test API Endpoints
```bash
# Test health check
curl http://localhost:8000/docs

# Test authentication
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test&password=test"
```

#### 2. Test Frontend
1. Open http://localhost:3000
2. Verify login page loads
3. Test navigation between pages
4. Test camera functionality
5. Verify responsive design

## 🔍 Troubleshooting

### Common Issues and Solutions

#### Docker Issues

**Problem**: Docker containers fail to start
```bash
# Check Docker status
sudo systemctl status docker

# Restart Docker
sudo systemctl restart docker

# Check logs
docker-compose logs
```

**Problem**: Port conflicts
```bash
# Check port usage
netstat -tulpn | grep :3000
netstat -tulpn | grep :8000

# Kill processes using ports
sudo kill -9 <PID>

# Or change ports in docker-compose.yml
```

#### Backend Issues

**Problem**: Database connection failed
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Test connection
psql -U postgres -h localhost -d attendance_db

# Check connection string
echo $DATABASE_URL
```

**Problem**: Face recognition library not found
```bash
# Install system dependencies
# Ubuntu/Debian:
sudo apt install cmake g++ libblas-dev liblapack-dev

# macOS:
brew install cmake

# Reinstall Python packages
pip install --force-reinstall -r requirements.txt
```

#### Frontend Issues

**Problem**: Node modules not found
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json

# Reinstall dependencies
npm install
```

**Problem**: Camera not working
1. Check browser permissions
2. Verify camera is not used by other applications
3. Test with different browser (Chrome recommended)
4. Check HTTPS requirement for camera access

#### Performance Issues

**Problem**: Slow face recognition
```bash
# Check system resources
htop
df -h

# Optimize database
psql -U postgres -d attendance_db -c "VACUUM ANALYZE;"

# Clear cache
redis-cli FLUSHALL
```

### Log Locations

#### Docker Logs
```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend
docker-compose logs postgres
docker-compose logs redis

# Follow logs in real-time
docker-compose logs -f backend
```

#### Local Development Logs
- Backend: Console output or configured log file
- Frontend: Browser developer console
- Database: PostgreSQL log files
- System: /var/log/ directory on Linux

## 🚀 Production Deployment

### Security Considerations

1. **Change Default Passwords**: Update all default passwords
2. **Use HTTPS**: Configure SSL/TLS certificates
3. **Environment Variables**: Use secure environment variable management
4. **Database Security**: Configure PostgreSQL security settings
5. **Firewall**: Configure appropriate firewall rules

### Performance Optimization

1. **Database Indexing**: Add indexes for frequently queried columns
2. **Caching**: Implement Redis caching for frequently accessed data
3. **Load Balancing**: Use nginx or similar for load balancing
4. **CDN**: Use CDN for static assets in production
5. **Monitoring**: Set up application monitoring and alerting

### Backup Strategy

1. **Database Backups**: Regular PostgreSQL backups
2. **File Backups**: Backup uploaded face images
3. **Configuration**: Backup environment configurations
4. **Code**: Version control with Git

## 📞 Support

If you encounter issues during installation:

1. Check this troubleshooting section
2. Review the main README.md file
3. Check GitHub issues for similar problems
4. Create a new issue with detailed error information
5. Include system information and error logs

## 🔄 Updates and Maintenance

### Updating the Application

#### Docker Updates
```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

#### Local Development Updates
```bash
# Backend
cd backend
git pull origin main
pip install -r requirements.txt

# Frontend
cd frontend
git pull origin main
npm install
```

### Regular Maintenance

1. **Database**: Regular backups and optimization
2. **Logs**: Monitor and rotate log files
3. **Security**: Update dependencies regularly
4. **Performance**: Monitor system resources
5. **Backups**: Test backup restoration procedures
