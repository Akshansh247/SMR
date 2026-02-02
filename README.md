# Smart Router Service

Intelligent routing service for AI inference requests. This service provides smart routing based on user tier, cost optimization, and latency requirements.

## 🎯 Features

- **Intelligent Routing**: Routes requests to optimal downstream AI services
- **User Tier Support**: FREE, PAID, and TENANT_PAID tiers with different capabilities
- **Cost Optimization**: Balances quality, cost, and latency based on routing constraints
- **Rate Limiting**: Per-tier daily request limits
- **Health Monitoring**: Comprehensive health checks for all dependencies
- **Async Architecture**: Built with FastAPI and async/await for high performance

## 📁 Project Structure

```
smart-router-service/
├── main.py                 # Application entry point
├── Dockerfile             # Docker container definition
├── docker-compose.yml     # Multi-container orchestration
├── requirements.txt       # Python dependencies
├── middleware/            # Custom middleware (logging, error handling, rate limiting)
├── models/               # Data models (request, response, database)
├── repositories/         # Database access layer
├── routes/              # API route handlers
├── services/            # Business logic (routing, metrics, inference proxy)
├── tests/               # Unit and integration tests
└── utils/               # Utility functions
```

## 🚀 Quick Start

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
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/smart_router_db"
export REDIS_URL="redis://localhost:6379/0"

# Run the service
uvicorn main:app --host 0.0.0.0 --port 8090
```

## 🌐 API Endpoints

### Health Check
```bash
GET /health
```

### Smart Inference
```bash
POST /api/v1/inference?user_tier={free|paid|tenant_paid}
Content-Type: application/json

{
  "input": [
    {
      "source": "Hello, how are you?"
    }
  ],
  "config": {
    "taskType": "nmt",
    "language": {
      "sourceLanguage": "en",
      "targetLanguage": "hi"
    }
  }
}
```

### Supported Task Types
- `nmt` - Neural Machine Translation
- `tts` - Text-to-Speech
- `asr` - Automatic Speech Recognition

## 📊 User Tiers

| Tier | Daily Limit | Routing Constraints | Response Fields |
|------|-------------|---------------------|-----------------|
| FREE | 100 | ❌ No | Basic (result, model) |
| PAID | 10,000 | ✅ Yes | Full (+ cost, latency) |
| TENANT_PAID | 100,000 | ✅ Yes | Full (+ cost, latency) |

## 🔧 Configuration

Environment variables:

- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `INFRA_DATABASE_URL` - Infrastructure DB connection string
- `CORS_ORIGINS` - Allowed CORS origins (comma-separated)
- `PORT` - Service port (default: 8090)
- `DEBUG` - Enable debug mode (default: false)

## 📝 API Documentation

Once the service is running, visit:
- Swagger UI: http://localhost:8100/docs
- OpenAPI JSON: http://localhost:8100/openapi.json

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_routing_service.py
```

## 🐳 Current Deployment

The service is currently running with:
- **API**: http://localhost:8100
- **Frontend**: http://localhost:3002
- **PostgreSQL**: localhost:5433
- **Redis**: localhost:6380

## 📦 Code Recovery

This code was extracted from the Docker image `dhruva-microservices-smart-router-service:latest` using:
```bash
docker create --name temp-extract dhruva-microservices-smart-router-service:latest
docker cp temp-extract:/app ./smart-router-service
docker rm temp-extract
```

## 🔗 Dependencies

See `requirements.txt` for full list. Key dependencies:
- FastAPI 0.104+
- SQLAlchemy 2.0+ (async)
- Redis 5.0+
- Pydantic 2.5+
- HTTPX 0.25+

## 📄 License

Internal project - All rights reserved

