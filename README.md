# Smart Router Service

Intelligent routing service for AI inference requests. This simplified version provides ASR (Automatic Speech Recognition), TTS (Text-to-Speech), and NMT (Neural Machine Translation) endpoints with mock service implementations.

## 🎯 Features

- **ASR (Automatic Speech Recognition)**: Convert speech audio to text
- **TTS (Text-to-Speech)**: Convert text to spoken audio
- **NMT (Neural Machine Translation)**: Translate text between languages
- **User Tier Support**: FREE and TENANT_PAID tiers
- **Health Monitoring**: Comprehensive health check endpoints
- **Async Architecture**: Built with FastAPI and async/await for high performance
- **Docker Support**: Containerized deployment with Docker and Docker Compose

## 📁 Project Structure

```
smart-router-service/
├── main.py                 # Application entry point
├── Dockerfile              # Docker container definition
├── docker-compose.yml      # Multi-container orchestration
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables template
├── .gitignore              # Git ignore rules
├── middleware/             # Custom middleware (auth, logging, error handling)
├── models/                 # Data models (request, response, database)
├── repositories/           # Database access layer
├── routes/                 # API route handlers (ASR, TTS, NMT, Health)
├── services/               # Business logic (routing, metrics, inference)
├── tests/                  # Unit and integration tests
└── utils/                  # Utility functions
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- Docker and Docker Compose (optional)

### Using Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f smart-router

# Stop all services
docker-compose down
```

### Manual Setup

```bash
# Clone the repository
cd smart-router-service

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your configuration

# Run the service
python main.py
# Or with uvicorn:
# uvicorn main:app --host 0.0.0.0 --port 8090
```

## 🌐 API Endpoints

### Base Information

```bash
GET /
```

Response:
```json
{
    "service": "smart-router-service",
    "message": "Smart Router Service",
    "version": "1.0.0"
}
```

### Health Check

```bash
GET /health
GET /health/detailed
```

### ASR (Automatic Speech Recognition)

```bash
POST /api/v1/asr/transcribe
Content-Type: application/json

{
    "input": [{
        "source": "audio_data_or_file_reference"
    }],
    "config": {
        "language": "en",
        "format": "json"
    }
}
```

**Response:**
```json
{
    "output": [{
        "source": "transcribed text",
        "target": "transcribed text"
    }],
    "config": {
        "language": "en"
    }
}
```

### TTS (Text-to-Speech)

```bash
POST /api/v1/tts/synthesize
Content-Type: application/json

{
    "input": [{
        "source": "Hello, world!"
    }],
    "config": {
        "language": "hi",
        "gender": "female"
    }
}
```

**Response:**
```json
{
    "audio": "base64_encoded_audio_data",
    "output": [{
        "source": "Hello, world!",
        "target": "audio_buffer_reference"
    }]
}
```

### NMT (Neural Machine Translation)

```bash
POST /api/v1/nmt/translate
Content-Type: application/json

{
    "inputsource": "Hello": [{
        ", how are you?"
    }],
    "config": {
        "language": {
            "sourceLanguage": "en",
            "targetLanguage": "hi"
        }
    }
}
```

**Response:**
```json
{
    "output": [{
        "source": "Hello, how are you?",
        "target": "नमस्ते, आप कैसे हैं?"
    }],
    "config": {
        "language": {
            "sourceLanguage": "en",
            "targetLanguage": "hi"
        }
    }
}
```

### Supported Languages

- **ASR**: en (English), hi (Hindi), ta (Tamil), te (Telugu), bn (Bengali)
- **TTS**: en, hi, ta, te, bn, mr (Marathi), gu (Gujarati)
- **NMT**: All combinations of: en, hi, ta, te, bn, mr, gu, ml (Malayalam), kn (Kannada)

## 📊 User Tiers

| Tier | Daily Limit | Routing Constraints | Response Fields |
|------|-------------|---------------------|-----------------|
| FREE | 100 | Basic round-robin | Basic (result, audio) |
| TENANT_PAID | 100,000 | Advanced routing | Full (result, audio, model, cost) |

## 🔧 Configuration

### Environment Variables

Create a `.env` file from the example:

```bash
cp .env.example .env
```

| Variable | Description | Default |
|----------|-------------|---------|
| `PORT` | Service port | `8090` |
| `HOST` | Service host | `0.0.0.0` |
| `DEBUG` | Enable debug mode | `false` |
| `CORS_ORIGINS` | Allowed CORS origins | `*` |
| `DATABASE_URL` | PostgreSQL connection string | (optional) |
| `REDIS_URL` | Redis connection string | (optional) |

## 📝 API Documentation

Once the service is running, visit:

- **Swagger UI**: http://localhost:8090/docs
- **OpenAPI JSON**: http://localhost:8090/openapi.json
- **ReDoc**: http://localhost:8090/redoc

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_routing_service.py

# Run specific test
pytest tests/test_endpoints.py::test_health_check -v
```

### Available Tests

- `test_health.py` - Health check endpoint tests
- `test_routing_service.py` - Routing logic tests
- `test_endpoints.py` - API endpoint tests

## 🐳 Docker Deployment

### Build Image

```bash
docker build -t smart-router-service:latest .
```

### Run Container

```bash
docker run -d \
    --name smart-router \
    -p 8090:8090 \
    -e PORT=8090 \
    -e DEBUG=false \
    smart-router-service:latest
```

### Docker Compose Services

The `docker-compose.yml` includes:
- Smart Router Service (port 8090)
- PostgreSQL (port 5433) - optional
- Redis (port 6380) - optional

## 📦 Dependencies

See `requirements.txt` for full list. Key dependencies:

- **FastAPI 0.104+** - Web framework
- **Uvicorn** - ASGI server
- **Pydantic 2.5+** - Data validation
- **Python-multipart** - Form data handling
- **Pytest 7.4+** - Testing framework
- **HTTPX 0.25+** - HTTP client

## 🔗 Related Services

This service is part of the AI4I (AI for Inclusion) platform:

- **AI4I Core**: Main microservices platform
- **AI4I Frontend**: React-based web interface
- **Kong Gateway**: API gateway and authentication

## 📄 License

Internal project - All rights reserved

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `pytest`
5. Submit a pull request

## 📞 Support

For issues and questions, please contact the AI4I development team.
