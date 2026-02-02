# Installation Guide

This guide covers the complete installation and setup process for the Smart Router Service.

## Prerequisites

### System Requirements

- **Operating System**: Linux, macOS, or Windows
- **Python**: Version 3.8 or higher
- **RAM**: Minimum 512MB (2GB recommended)
- **Disk Space**: Minimum 100MB for application files

### Required Software

1. **Python 3.8+**
   ```bash
   # Check Python version
   python3 --version
   
   # Install Python (if needed)
   # Ubuntu/Debian:
   sudo apt update
   sudo apt install python3.8 python3-pip python3-venv
   
   # macOS (using Homebrew):
   brew install python@3.8
   ```

2. **pip** (Python package manager)
   ```bash
   # Upgrade pip
   pip3 install --upgrade pip
   ```

3. **Git** (for version control)
   ```bash
   # Ubuntu/Debian:
   sudo apt install git
   
   # macOS:
   brew install git
   ```

4. **Docker & Docker Compose** (optional, for containerized deployment)
   ```bash
   # Ubuntu/Debian:
   sudo apt install docker.io docker-compose
   
   # Start Docker service:
   sudo systemctl start docker
   sudo systemctl enable docker
   
   # Add user to docker group:
   sudo usermod -aG docker $USER
   ```

## Installation Methods

### Method 1: Local Installation (Recommended for Development)

#### Step 1: Clone the Repository

```bash
# Navigate to project directory
cd /home/ubuntu/SMR/smart-router-service

# Or clone if not already present:
# git clone <repository-url>
# cd smart-router-service
```

#### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# Linux/macOS:
source venv/bin/activate

# Windows:
# venv\Scripts\activate
```

#### Step 3: Install Dependencies

```bash
# Upgrade pip inside virtual environment
pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt
```

#### Step 4: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit configuration (optional)
nano .env
```

Example `.env` file:
```env
# Service Configuration
PORT=8090
HOST=0.0.0.0
DEBUG=false

# CORS Configuration
CORS_ORIGINS=*

# Database (optional - service works without DB)
# DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/smart_router_db

# Redis (optional - service works without Redis)
# REDIS_URL=redis://localhost:6379/0
```

#### Step 5: Verify Installation

```bash
# Test Python imports
python -c "from main import app; print('Import successful')"

# Run the application
python main.py
```

The service should start and be accessible at http://localhost:8090

### Method 2: Docker Installation

#### Step 1: Build Docker Image

```bash
# Build the image
docker build -t smart-router-service:latest .
```

#### Step 2: Run Container

```bash
# Run with default settings
docker run -d \
    --name smart-router \
    -p 8090:8090 \
    smart-router-service:latest

# Run with custom configuration
docker run -d \
    --name smart-router \
    -p 8090:8090 \
    -e PORT=8090 \
    -e DEBUG=false \
    -e CORS_ORIGINS="*" \
    smart-router-service:latest
```

#### Step 3: Using Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f smart-router

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build
```

### Method 3: Systemd Service (Linux Production)

#### Step 1: Create Service User

```bash
# Create dedicated user
sudo useradd -r -s /bin/false smart-router

# Set permissions
sudo chown -R smart-router:smart-router /opt/smart-router-service
```

#### Step 2: Create Systemd Unit File

Create `/etc/systemd/system/smart-router.service`:

```ini
[Unit]
Description=Smart Router Service
After=network.target

[Service]
Type=simple
User=smart-router
WorkingDirectory=/opt/smart-router-service
Environment=PATH=/opt/smart-router-service/venv/bin
Environment=PYTHONUNBUFFERED=1
ExecStart=/opt/smart-router-service/venv/bin/python main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

#### Step 3: Enable and Start Service

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service
sudo systemctl enable smart-router

# Start service
sudo systemctl start smart-router

# Check status
sudo systemctl status smart-router

# View logs
sudo journalctl -u smart-router -f
```

## Verification

### Health Check

```bash
# Basic health check
curl http://localhost:8090/health

# Detailed health check
curl http://localhost:8090/health/detailed
```

### API Test

```bash
# Test root endpoint
curl http://localhost:8090/

# Test ASR endpoint
curl -X POST http://localhost:8090/api/v1/asr/transcribe \
    -H "Content-Type: application/json" \
    -d '{"input": [{"source": "test audio"}], "config": {"language": "en"}}'

# Test TTS endpoint
curl -X POST http://localhost:8090/api/v1/tts/synthesize \
    -H "Content-Type: application/json" \
    -d '{"input": [{"source": "Hello, world!"}], "config": {"language": "en"}}'

# Test NMT endpoint
curl -X POST http://localhost:8090/api/v1/nmt/translate \
    -H "Content-Type: application/json" \
    -d '{"inputsource": [{"source": "Hello"}], "config": {"language": {"sourceLanguage": "en", "targetLanguage": "hi"}}}'
```

### Swagger UI

Access the interactive API documentation:
- URL: http://localhost:8090/docs

## Troubleshooting

### Common Issues

#### 1. Port Already in Use

```bash
# Check what's using port 8090
sudo lsof -i :8090

# Kill the process
sudo kill <PID>

# Or use a different port
export PORT=8091
```

#### 2. Python Version Error

```bash
# Check Python version
python3 --version

# If below 3.8, install newer version
# Ubuntu 20.04+ has Python 3.8+ by default
```

#### 3. Module Not Found Errors

```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

#### 4. Docker Permission Denied

```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Log out and log back in
# Or use:
newgrp docker
```

#### 5. CORS Errors

If you see CORS errors in browser:
```bash
# Update CORS_ORIGINS in .env
CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# Restart the service
```

### Logs

#### Application Logs

```bash
# View application logs (when running directly)
python main.py 2>&1 | tee app.log

# View Docker logs
docker-compose logs -f

# View systemd logs
sudo journalctl -u smart-router -f
```

### Getting Help

If you encounter issues not covered here:

1. Check the [README.md](README.md) for additional information
2. Review test files in `tests/` for usage examples
3. Check GitHub issues for known problems
4. Contact the development team

## Next Steps

After successful installation:

1. Review the [API Documentation](http://localhost:8090/docs)
2. Run tests: `pytest`
3. Explore the codebase structure
4. Configure production settings
5. Set up monitoring and logging
