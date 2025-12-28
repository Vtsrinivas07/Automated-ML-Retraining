# 🤖 Automated ML Model Retraining Service

[![Python](https://img.shields.io/badge/Python-3.10-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)
[![Celery](https://img.shields.io/badge/Celery-5.3-brightgreen.svg)](https://docs.celeryproject.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)

A **production-grade MLOps service** that automatically monitors machine learning model performance, triggers retraining when accuracy degrades, and seamlessly deploys improved models.

---

## 🎯 Overview

This service implements a complete automated ML pipeline that:
- **Monitors** model performance metrics via REST API
- **Detects** performance degradation below configurable thresholds
- **Triggers** asynchronous model retraining using Celery task queue
- **Validates** new models before deployment
- **Deploys** only improved models automatically
- **Schedules** periodic performance checks using Celery Beat

---

## 🏗️ Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   FastAPI   │─────▶│  RabbitMQ    │─────▶│   Celery    │
│     API     │      │   Message    │      │   Worker    │
│             │      │    Broker    │      │             │
└─────────────┘      └──────────────┘      └─────────────┘
       │                                           │
       │                                           │
       ▼                                           ▼
┌─────────────┐                           ┌─────────────┐
│   Metrics   │                           │  Retrain &  │
│  Endpoint   │                           │   Deploy    │
└─────────────┘                           └─────────────┘
                                                  │
                                                  ▼
                                          ┌─────────────┐
                                          │   Celery    │
                                          │    Beat     │
                                          │ (Scheduler) │
                                          └─────────────┘
```

---

## 📁 Project Structure

```
automated-ml-retraining/
│
├── app/
│   ├── main.py                    # FastAPI application entry point
│   │
│   ├── core/
│   │   ├── config.py              # Configuration and constants
│   │   ├── celery_app.py          # Celery application setup
│   │   └── lock.py                # Retraining cooldown mechanism
│   │
│   ├── api/
│   │   ├── metrics.py             # Metrics submission endpoint
│   │   └── model.py               # Model info & health endpoints
│   │
│   ├── tasks/
│   │   ├── monitor.py             # Performance monitoring task
│   │   ├── retrain.py             # Model retraining task
│   │   └── deploy.py              # Model deployment task
│   │
│   ├── ml/
│   │   ├── data.py                # Data loading utilities
│   │   ├── train.py               # Model training logic
│   │   └── evaluate.py            # Model evaluation
│   │
│   └── models/                    # Stored models and metadata
│       ├── current_model.pkl
│       └── metadata.json
│
├── Dockerfile                     # Container definition
├── docker-compose.yml             # Multi-container orchestration
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

---

## 🚀 Features

### ✅ Automated Performance Monitoring
- REST API endpoint for metrics submission
- Periodic scheduled checks via Celery Beat (every 2 minutes)
- Configurable accuracy threshold (default: 85%)

### ✅ Intelligent Retraining
- Asynchronous task execution with Celery
- Cooldown mechanism to prevent excessive retraining
- Train-test split with proper validation

### ✅ Safe Model Deployment
- Only deploys models with improved accuracy
- Atomic model replacement
- Metadata tracking (accuracy, timestamp)

### ✅ Production-Ready Infrastructure
- Fully Dockerized with docker-compose
- RabbitMQ message broker for reliability
- Health check endpoints
- Comprehensive logging

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **API Framework** | FastAPI | High-performance REST API |
| **Task Queue** | Celery | Asynchronous task execution |
| **Message Broker** | RabbitMQ | Reliable message queuing |
| **Scheduler** | Celery Beat | Periodic task scheduling |
| **ML Framework** | scikit-learn | Model training & evaluation |
| **Data Processing** | Pandas, NumPy | Data manipulation |
| **Data Source** | KaggleHub | Dynamic dataset loading |
| **Containerization** | Docker | Deployment consistency |

---

## 📊 Dataset

### UCI Heart Disease Dataset

This project uses the **UCI Heart Disease Dataset** from Kaggle, automatically downloaded using **KaggleHub**.

**Key Features:**
- **No manual dataset management** - Dataset is downloaded automatically
- **Cached locally** - Downloaded once, reused thereafter
- **Version controlled** - Kaggle manages dataset versions
- **Production-ready** - Demonstrates real-world data fetching

**Dataset Details:**
- **Source**: Kaggle (`johnsmith88/heart-disease-dataset`)
- **Type**: Binary Classification (Heart Disease Prediction)
- **Size**: ~303 samples, 13 features
- **Target**: Heart disease presence (0 = no disease, 1 = disease)

### Setup Kaggle API Credentials

To enable automatic dataset download, you need Kaggle API credentials:

#### Option 1: Kaggle Config File (Recommended)
```bash
# 1. Get your API key from https://www.kaggle.com/account
# 2. Create ~/.kaggle/kaggle.json with:
{
  "username": "your_username",
  "key": "your_api_key"
}

# 3. Set permissions (Linux/Mac)
chmod 600 ~/.kaggle/kaggle.json
```

#### Option 2: Environment Variables (Docker)
```yaml
# In docker-compose.yml, add to each service:
environment:
  - KAGGLE_USERNAME=your_username
  - KAGGLE_KEY=your_api_key
```

#### Option 3: Mount Kaggle Config (Docker)
```yaml
# In docker-compose.yml, add to each service:
volumes:
  - ~/.kaggle:/root/.kaggle:ro
```

**Note**: The dataset will be automatically downloaded on first run and cached locally for subsequent runs.

For more details, see [DATASET.md](DATASET.md).

---

## 📦 Installation & Setup

### Prerequisites
- Docker & Docker Compose
- Python 3.10+ (for local development)

### Quick Start with Docker (Recommended)

1. **Clone the repository**
```bash
git clone <repository-url>
cd automated-ml-retraining
```

2. **Start all services**
```bash
docker-compose up --build
```

This will start:
- **FastAPI API** on `http://localhost:8000`
- **RabbitMQ Management UI** on `http://localhost:15672` (guest/guest)
- **Celery Worker** for task processing
- **Celery Beat** for scheduled monitoring

3. **Verify services are running**
```bash
# Check API health
curl http://localhost:8000/health

# Check model status
curl http://localhost:8000/api/model/info
```

### Local Development Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start RabbitMQ (requires Docker)
docker run -d -p 5672:5672 -p 15672:15672 rabbitmq:3.12-management

# Terminal 1: Start FastAPI
uvicorn app.main:app --reload

# Terminal 2: Start Celery Worker
celery -A app.core.celery_app worker --loglevel=info

# Terminal 3: Start Celery Beat
celery -A app.core.celery_app beat --loglevel=info
```

---

## 📖 Usage

### 1. Submit Performance Metrics

Trigger a performance check by submitting current model metrics:

```bash
curl -X POST http://localhost:8000/api/metrics \
  -H "Content-Type: application/json" \
  -d '{"accuracy": 0.78}'
```

**Response:**
```json
{
  "status": "success",
  "message": "Metrics received and performance check triggered",
  "submitted_accuracy": 0.78
}
```

### 2. Check Model Information

Get current deployed model details:

```bash
curl http://localhost:8000/api/model/info
```

**Response:**
```json
{
  "status": "deployed",
  "message": "Model is currently deployed",
  "accuracy": 0.92,
  "trained_at": "2025-12-25T13:30:45.123456",
  "model_exists": true
}
```

### 3. Health Check

```bash
curl http://localhost:8000/api/model/health
```

### 4. API Documentation

Interactive API docs available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## ⚙️ Configuration

Edit `app/core/config.py` to customize:

```python
# Performance threshold
ACCURACY_THRESHOLD = 0.85  # Trigger retraining below 85%

# Celery broker
CELERY_BROKER_URL = "amqp://rabbitmq:5672//"

# Model paths
MODEL_PATH = BASE_DIR / "models" / "current_model.pkl"
METADATA_PATH = BASE_DIR / "models" / "metadata.json"
```

Edit `app/core/lock.py` for retraining cooldown:

```python
COOLDOWN_SECONDS = 300  # 5 minutes between retraining attempts
```

Edit `app/core/celery_app.py` for monitoring schedule:

```python
celery_app.conf.beat_schedule = {
    "check-model-performance": {
        "task": "app.tasks.monitor.check_model_performance",
        "schedule": crontab(minute="*/2"),  # Every 2 minutes
    }
}
```

---

## 🔄 Workflow

1. **Metrics Submission** → API receives performance metrics
2. **Performance Check** → Celery task evaluates current model
3. **Threshold Detection** → If accuracy < threshold AND cooldown passed
4. **Retraining Triggered** → Async task trains new model
5. **Model Evaluation** → New model tested on validation set
6. **Deployment Decision** → Deploy only if accuracy improved
7. **Atomic Update** → Replace current model with new version
8. **Metadata Update** → Store accuracy and timestamp

---

## 📊 Monitoring

### RabbitMQ Management UI
Access at `http://localhost:15672` (guest/guest)
- View task queues
- Monitor message rates
- Check worker connections

### Celery Logs
```bash
# View worker logs
docker logs ml-worker -f

# View beat scheduler logs
docker logs ml-beat -f

# View API logs
docker logs ml-api -f
```

---

## 🧪 Testing

### Manual Testing

```bash
# 1. Submit low accuracy to trigger retraining
curl -X POST http://localhost:8000/api/metrics \
  -H "Content-Type: application/json" \
  -d '{"accuracy": 0.70}'

# 2. Wait ~30 seconds for retraining to complete

# 3. Check updated model info
curl http://localhost:8000/api/model/info
```

### Expected Behavior
- Performance check triggered immediately
- Retraining starts if threshold breached
- New model deployed if accuracy improved
- Cooldown prevents rapid retraining

---

## 🐛 Troubleshooting

### Services won't start
```bash
# Check Docker status
docker ps

# View service logs
docker-compose logs

# Restart services
docker-compose down
docker-compose up --build
```

### RabbitMQ connection issues
```bash
# Verify RabbitMQ is running
docker ps | grep rabbitmq

# Check RabbitMQ logs
docker logs ml-rabbitmq
```

### Model not retraining
- Check accuracy threshold in `config.py`
- Verify cooldown period hasn't blocked retraining
- Check worker logs for errors

---

## 🚀 Production Deployment

### Environment Variables

Create `.env` file:
```env
CELERY_BROKER_URL=amqp://user:pass@rabbitmq:5672//
ACCURACY_THRESHOLD=0.85
COOLDOWN_SECONDS=300
```

### Security Considerations
- Change RabbitMQ default credentials
- Configure CORS appropriately in `main.py`
- Use environment variables for sensitive config
- Implement authentication for API endpoints
- Use HTTPS in production

### Scaling
```bash
# Scale Celery workers
docker-compose up --scale worker=3
```

---

## 📝 Key Implementation Details

### Retraining Cooldown
Prevents excessive retraining by enforcing minimum time between attempts:
```python
# app/core/lock.py
COOLDOWN_SECONDS = 300  # 5 minutes
```

### Deployment Safety
Only deploys models with improved accuracy:
```python
# app/tasks/deploy.py
if new_metadata["accuracy"] <= old_metadata["accuracy"]:
    return "Rejected: Worse model"
```

### Asynchronous Execution
All heavy operations run asynchronously:
```python
# Non-blocking task execution
check_model_performance.delay()
retrain_model.delay()
```

---

## 📚 API Reference

### POST `/api/metrics`
Submit model performance metrics

**Request Body:**
```json
{
  "accuracy": 0.78
}
```

### GET `/api/model/info`
Get current model information

### GET `/api/model/health`
Service health check

### GET `/`
Service information and available endpoints

---

## 🎓 Learning Outcomes

This project demonstrates:
- ✅ MLOps pipeline design
- ✅ Asynchronous task processing
- ✅ Message queue architecture
- ✅ REST API development
- ✅ Containerization & orchestration
- ✅ Production-grade error handling
- ✅ Automated ML workflows

---

## 📄 License

This project is created for educational and interview purposes.

---

## 👤 Author

**Srinivas**  
ML Engineer Candidate - Reaidy.io

---

## 🙏 Acknowledgments

Built with:
- FastAPI for modern Python APIs
- Celery for distributed task processing
- RabbitMQ for reliable messaging
- scikit-learn for ML capabilities
- Docker for containerization

---

**⭐ This is a production-ready, interview-selection level project demonstrating advanced MLOps capabilities.**
