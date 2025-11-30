# 🗳️ PulsePolls

A modern, production-ready polling application inspired by Typeform, featuring real-time voting, duplicate detection, and comprehensive admin controls. Built with Flask, MongoDB, Vue 3, and designed for cloud-native deployment.

[![CI/CD Pipeline](https://img.shields.io/badge/CI%2FCD-Jenkins-blue)](https://jenkins.io/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)](https://docs.docker.com/compose/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)](https://www.python.org/)
[![Vue.js](https://img.shields.io/badge/Vue.js-3.4-4FC08D?logo=vue.js)](https://vuejs.org/)

---

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Quick Start](#-quick-start)
- [API Documentation](#-api-documentation)
- [Frontend Routes](#-frontend-routes)
- [Testing](#-testing)
- [CI/CD Pipeline](#-cicd-pipeline)
- [Configuration](#-configuration)
- [Development](#-development)
- [Deployment](#-deployment)
- [Monitoring](#-monitoring)

---

## ✨ Features

### Core Functionality
- **📊 Real-time Poll Creation** - Create polls with dynamic options and instant sharing
- **🗳️ Smart Voting System** - Single-choice voting with duplicate detection via fingerprinting
- **📈 Live Results** - Real-time percentage calculations and visual progress bars
- **🔒 Admin Controls** - Secure poll management with admin secrets
- **🌍 Public/Private Polls** - Toggle visibility and control who can discover your polls
- **🔄 Poll Management** - Update questions, visibility, or delete polls entirely

### Technical Features
- **🚀 Containerized Architecture** - Fully Dockerized with docker-compose orchestration
- **📊 Prometheus Metrics** - Built-in monitoring and observability
- **🔄 Health Checks** - Service-level health monitoring for all containers
- **🎯 Duplicate Vote Prevention** - Multi-factor fingerprinting (IP + User-Agent + Cookie)
- **✅ Comprehensive Testing** - 20+ unit and integration tests with 100% pass rate
- **🔐 CORS Support** - Configurable cross-origin resource sharing
- **📝 Structured Logging** - JSON-formatted HTTP request logging

---

## 🏗️ Architecture

### Technology Stack

#### Backend
- **Framework**: Flask 3.0.2 with Gunicorn (2 workers, 4 threads)
- **Database**: MongoDB 6 with automatic index creation
- **Monitoring**: Prometheus metrics via prometheus-flask-exporter
- **Testing**: pytest with mongomock for unit/integration tests

#### Frontend
- **Framework**: Vue 3.4 with Composition API
- **UI Library**: Vuetify 3.5 (Material Design)
- **Build Tool**: Vite 5.2 with optimized production builds
- **HTTP Client**: Axios for API communication
- **Routing**: Vue Router 4.3 with client-side navigation
- **Server**: Nginx 1.25 serving static assets and proxying API

#### Infrastructure
- **Orchestration**: Docker Compose with multi-stage builds
- **Networks**: Isolated frontend/backend networks for security
- **Volumes**: Persistent MongoDB data storage
- **CI/CD**: Jenkins pipeline with automated testing and ECR deployment

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Nginx (Port 80)                     │
│  ┌─────────────┐              ┌────────────────────┐  │
│  │   Static    │              │   API Proxy        │  │
│  │   Assets    │              │   /api/* → :5000   │  │
│  └─────────────┘              └────────────────────┘  │
└────────────┬────────────────────────────┬──────────────┘
             │                            │
             │ Frontend Network           │ Frontend Network
             │                            │
             ▼                            ▼
    ┌─────────────────┐         ┌──────────────────────┐
    │   Vue 3 SPA     │         │   Flask API          │
    │   (Built)       │         │   Gunicorn WSGI      │
    └─────────────────┘         │   Port 5000          │
                                 └──────────┬───────────┘
                                            │ Backend Network
                                            ▼
                                 ┌──────────────────────┐
                                 │   MongoDB 6          │
                                 │   Port 27017         │
                                 │   Persistent Volume  │
                                 └──────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- **Docker**: 20.10+ 
- **Docker Compose**: 2.0+
- **Git**: For cloning the repository

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/kobi-nesher/pulse-polls.git
   cd polls-app
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Build and start services**
   ```bash
   docker compose build
   docker compose up -d
   ```

4. **Access the application**
   - **Frontend**: http://localhost (port 80)
   - **API**: http://localhost/api
   - **Health Check**: http://localhost/api/health

### Quick Test

Create your first poll:
```bash
curl -X POST http://localhost/api/polls \
  -H 'Content-Type: application/json' \
  -d '{
    "question": "What is your favorite programming language?",
    "options": ["Python", "JavaScript", "Go", "Rust"],
    "is_public": true
  }'
```

---

## 📡 API Documentation

### Base URL
- **Development**: `http://localhost/api`
- **Production**: `https://your-domain.com/api`

### Endpoints

#### **Create Poll**
```http
POST /api/polls
Content-Type: application/json

{
  "question": "Your question here?",
  "options": ["Option 1", "Option 2", "Option 3"],
  "is_public": true
}
```

**Response** (201 Created):
```json
{
  "poll_id": "550e8400-e29b-41d4-a716-446655440000",
  "admin_secret": "a1b2c3d4e5f6...",
  "share_url": "http://localhost/p/550e8400-e29b-41d4-a716-446655440000"
}
```

#### **Get Poll Details**
```http
GET /api/polls/:poll_id
```

**Response** (200 OK):
```json
{
  "poll_id": "550e8400-e29b-41d4-a716-446655440000",
  "question": "Your question here?",
  "options": [
    {"id": "opt-1", "text": "Option 1", "votes": 0},
    {"id": "opt-2", "text": "Option 2", "votes": 0}
  ],
  "is_public": true,
  "created_at": "2025-10-18T12:00:00Z",
  "share_url": "http://localhost/p/550e8400-e29b-41d4-a716-446655440000"
}
```

#### **Submit Vote**
```http
POST /api/polls/:poll_id/votes
Content-Type: application/json

{
  "option_id": "opt-1"
}
```

**Response** (200 OK):
```json
{
  "ok": true
}
```

**Duplicate Vote** (409 Conflict):
```json
{
  "error": "Duplicate vote detected"
}
```

#### **Get Poll Results**
```http
GET /api/polls/:poll_id/results
```

**Response** (200 OK):
```json
{
  "question": "Your question here?",
  "options": [
    {"id": "opt-1", "text": "Option 1", "votes": 15, "pct": 75.0},
    {"id": "opt-2", "text": "Option 2", "votes": 5, "pct": 25.0}
  ]
}
```

#### **List Public Polls**
```http
GET /api/polls/public?sort=latest&limit=20
```

**Query Parameters**:
- `sort`: `latest` (default) or `top` (by vote count)
- `limit`: 1-50 (default: 20)

#### **Update Poll** (Admin)
```http
PATCH /api/polls/:poll_id
Content-Type: application/json
X-Admin-Secret: your-admin-secret

{
  "question": "Updated question?",
  "is_public": false
}
```

#### **Delete Poll** (Admin)
```http
DELETE /api/polls/:poll_id
X-Admin-Secret: your-admin-secret
```

#### **Health Check**
```http
GET /api/health
```

**Response** (200 OK):
```json
{
  "ok": true
}
```

---

## 🎨 Frontend Routes

| Route | Component | Description |
|-------|-----------|-------------|
| `/` | `PublicIndex.vue` | Browse public polls with latest/top sorting |
| `/create` | `CreatePoll.vue` | Interactive poll creation form |
| `/p/:pollId` | `VotePoll.vue` | Cast your vote on a specific poll |
| `/p/:pollId/results` | `Results.vue` | Live results with admin controls |

### Key Features by Route

#### `/` - Public Index
- Toggle between latest and top-voted polls
- Responsive card grid layout
- Skeleton loaders for better UX
- Direct links to vote or view results

#### `/create` - Create Poll
- Dynamic option management (add/remove)
- Form validation
- Instant admin secret generation
- Copy-to-clipboard functionality
- Public/private toggle

#### `/p/:pollId` - Vote
- Single-choice radio button interface
- Real-time validation
- Automatic fingerprint cookie generation
- Graceful duplicate vote handling
- Quick navigation to results

#### `/p/:pollId/results` - Results
- Live percentage calculations
- Visual progress bars (Vuetify)
- Refresh button for real-time updates
- Admin panel with:
  - Question editing
  - Visibility toggling
  - Poll deletion with confirmation
  - Password-protected actions

---

## ✅ Testing

### Test Suite Overview

**Total Tests**: 20 (10 unit + 10 integration)  
**Coverage**: Core API functionality, authentication, voting logic, admin operations  
**Success Rate**: 100% pass rate  
**Execution Time**: ~0.26 seconds

### Running Tests

#### Run All Tests
```bash
docker compose up -d
docker build -f backend/Dockerfile.unit-test -t polls-tests backend
docker run --rm --network polls-app_backend polls-tests
docker compose down
```

#### Run Unit Tests Only
```bash
docker run --rm --network polls-app_backend polls-tests pytest tests/unit -v
```

#### Run Integration Tests Only
```bash
docker run --rm --network polls-app_backend polls-tests pytest tests/integration -v
```

### Unit Tests (`tests/unit/`)

1. ✅ **test_create_poll_success** - Valid poll creation
2. ✅ **test_create_poll_missing_question** - Missing question validation
3. ✅ **test_create_poll_empty_options** - Empty options validation
4. ✅ **test_create_poll_insufficient_options** - Minimum 2 options check
5. ✅ **test_vote_on_poll_success** - Successful vote submission
6. ✅ **test_vote_invalid_option** - Invalid option handling
7. ✅ **test_get_poll_results** - Results with percentages
8. ✅ **test_get_public_polls** - Public poll listing
9. ✅ **test_get_poll_not_found** - 404 handling
10. ✅ **test_health_endpoint** - Health check validation

### Integration Tests (`tests/integration/`)

1. ✅ **test_vote_duplicate_detection** - Fingerprint-based duplicate prevention
2. ✅ **test_public_index_filters_private** - Privacy enforcement
3. ✅ **test_admin_delete_poll** - Complete poll deletion with votes
4. ✅ **test_complete_poll_lifecycle** - End-to-end workflow
5. ✅ **test_admin_update_poll_visibility** - Visibility toggling
6. ✅ **test_admin_update_poll_question** - Question modification
7. ✅ **test_unauthorized_admin_actions** - Authorization enforcement
8. ✅ **test_public_polls_sorting_by_votes** - Top sorting accuracy
9. ✅ **test_vote_count_persistence_across_requests** - Data persistence
10. ✅ **test_share_url_generation** - URL generation correctness

---

## 🔄 CI/CD Pipeline

### Jenkins Pipeline Stages

The application uses a comprehensive Jenkins pipeline with the following stages:

```groovy
1. Checkout           → Clone repository, clean workspace
2. Prepare Env        → Load secrets from Jenkins credentials
3. Compile (Build)    → Build API Docker image
4. Unit Test          → Run pytest unit tests in isolated container
5. Package            → Build frontend and MongoDB images
6. Integration Tests  → Run end-to-end tests against full stack
7. Versioning         → Auto-increment semantic version (vX.Y.Z)
8. Publish            → Push images to AWS ECR with version tags
9. Deploy             → Update Helm values and trigger ArgoCD
```

### Pipeline Features

- **Automated Testing**: All tests must pass before deployment
- **Semantic Versioning**: Automatic version calculation from git tags
- **Multi-stage Docker Builds**: Optimized image sizes
- **ECR Integration**: Secure image storage in AWS
- **GitOps Deployment**: Updates Helm chart repository automatically
- **Rollback Support**: Version tags enable easy rollbacks
- **Clean Workspace**: Automatic cleanup after each run

### Running the Pipeline

Triggered automatically on:
- Push to `main` branch
- Pull request creation
- Manual trigger from Jenkins UI

### Version Management

```bash
# Current version calculation
v1.2.3 → v1.2.4 (auto-increment patch)

# Tags applied to images
api-v1.2.4
web-v1.2.4
api-latest (on main branch)
web-latest (on main branch)
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file from `.env.example`:

```bash
# MongoDB Configuration
MONGO_URI=mongodb://mongo:27017/pollsdb

# Application URLs
BASE_URL=http://localhost
VITE_API_URL=http://api:5000/api

# Security
ADMIN_PASSWORD=your-strong-admin-password-here

# CORS Configuration (comma-separated)
CORS_ORIGINS=http://localhost,http://localhost:8081
```

### Docker Compose Configuration

#### Service Overrides

Create `docker-compose.override.yml` for local development:

```yaml
services:
  api:
    environment:
      - FLASK_ENV=development
    ports:
      - "5000:5000"
  
  mongo:
    ports:
      - "27017:27017"
```

#### Production Configuration

```yaml
services:
  web:
    ports:
      - "443:443"
    volumes:
      - ./ssl:/etc/nginx/ssl:ro
```

---

## 💻 Development

### Project Structure

```
polls-app/
├── backend/                    # Flask API
│   ├── app.py                 # Main application file
│   ├── gunicorn.conf.py       # WSGI server configuration
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile             # Production image
│   ├── Dockerfile.unit-test   # Testing image
│   └── tests/
│       ├── conftest.py        # Pytest configuration
│       ├── unit/              # Unit tests
│       └── integration/       # Integration tests
│
├── frontend/                   # Vue 3 SPA
│   ├── src/
│   │   ├── App.vue            # Root component
│   │   ├── main.js            # App initialization
│   │   ├── api.js             # Axios client
│   │   ├── components/        # Reusable components
│   │   │   └── PollCard.vue
│   │   ├── views/             # Route components
│   │   │   ├── CreatePoll.vue
│   │   │   ├── PublicIndex.vue
│   │   │   ├── Results.vue
│   │   │   └── VotePoll.vue
│   │   ├── router/            # Vue Router config
│   │   └── utils/             # Utility functions
│   ├── index.html             # HTML entry point
│   ├── vite.config.js         # Vite configuration
│   ├── nginx.conf             # Nginx server config
│   └── Dockerfile             # Multi-stage build
│
├── docker-compose.yml          # Service orchestration
├── .env.example               # Environment template
├── Jenkinsfile                # CI/CD pipeline
└── README.md                  # This file
```

### Local Development Setup

#### Backend Development

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Run Flask dev server
export MONGO_URI=mongodb://localhost:27017/pollsdb
export BASE_URL=http://localhost:8081
export CORS_ORIGINS=http://localhost:8081
python app.py
```

#### Frontend Development

```bash
# Install dependencies
cd frontend
npm install

# Run Vite dev server
npm run dev
# Access at http://localhost:5173
```

### Code Style

#### Backend (Python)
- Follow PEP 8 style guide
- Type hints for function signatures
- Docstrings for complex functions

#### Frontend (Vue/JavaScript)
- ESLint for code quality
- Composition API preferred
- Component-based architecture

---

## 🚢 Deployment

### Kubernetes Deployment

The application is designed for Kubernetes deployment using Helm:

```bash
# Install using Helm chart (from polls-helm repository)
helm install polls-app ./polls-helm \
  --set api.imageTag=v1.2.4 \
  --set web.imageTag=v1.2.4 \
  --set mongodb.auth.enabled=true
```

### AWS EKS Deployment

1. **ECR Setup**: Images are pushed to AWS ECR
2. **EKS Cluster**: Managed via Terraform (polls-infra)
3. **ArgoCD**: GitOps deployment from polls-helm repository
4. **Monitoring**: Prometheus + Grafana stack
5. **Logging**: ELK stack (Elasticsearch + Kibana)

### Environment-Specific Configuration

| Environment | Base URL | MongoDB | Replicas |
|-------------|----------|---------|----------|
| Development | localhost | Single instance | 1 |
| Staging | staging.example.com | 3-node replica set | 2 |
| Production | polls.example.com | 5-node replica set | 5 |

---

## 📊 Monitoring

### Prometheus Metrics

The application exposes Prometheus metrics at `/metrics`:

**Custom Metrics**:
- `polls_created_total` - Total polls created
- `poll_votes_total{poll_id}` - Votes per poll
- `poll_vote_duplicates_total{poll_id}` - Duplicate vote attempts
- `poll_vote_failures_total{poll_id}` - Failed vote attempts
- `poll_public_requests_total{sort}` - Public listing requests
- `poll_results_requests_total` - Results page views
- `mongo_operation_seconds{operation}` - MongoDB operation latency

**Standard Metrics**:
- HTTP request duration
- Request rate
- Error rate
- Active connections

### Grafana Dashboards

Access Grafana dashboards:
```bash
kubectl port-forward -n monitoring svc/prometheus-stack-grafana 3000:80
```

### Logging

**Backend Logs** (JSON format):
```json
{
  "event": "http_request",
  "method": "POST",
  "path": "/api/polls",
  "status": 201,
  "remote_addr": "192.168.1.1",
  "user_agent": "Mozilla/5.0...",
  "content_length": 145
}
```

**Access Logs**:
```bash
# View API logs
docker compose logs -f api

# View Nginx logs
docker compose logs -f web

# View MongoDB logs
docker compose logs -f mongo
```

---

## 🔐 Security Features

### Authentication & Authorization
- **Admin Secrets**: Cryptographically secure 16-byte hex tokens
- **Global Admin Password**: Environment-based override capability
- **Header-based Auth**: `X-Admin-Secret` header validation

### Vote Integrity
- **Multi-factor Fingerprinting**: IP + User-Agent + Cookie
- **Database Constraints**: Unique compound index on `(poll_id, fingerprint)`
- **Client-side Token**: Persistent `vfp` cookie (1-year expiry)

### Network Security
- **Isolated Networks**: Frontend and backend on separate Docker networks
- **Minimal Attack Surface**: Only port 80/443 exposed
- **CORS Protection**: Configurable allowed origins

### Data Protection
- **Input Validation**: Server-side validation for all inputs
- **MongoDB Injection Prevention**: Parameterized queries
- **XSS Prevention**: Vue 3 auto-escaping templates

---

## 🤝 Contributing

### Development Workflow

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`docker build -f backend/Dockerfile.unit-test -t tests backend && docker run tests`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Commit Message Convention

```
feat: add support for multi-choice polls
fix: resolve duplicate vote detection issue
docs: update API documentation
test: add tests for admin endpoints
chore: update dependencies
```

---

## 📝 License

This project is part of a DevOps portfolio demonstrating modern application development, containerization, and cloud-native deployment practices.

---

## 👥 Authors

**Kobi Nesher**  
DevOps Engineer | Cloud Architect

---

## 🙏 Acknowledgments

- **Flask** - Micro web framework for Python
- **Vue.js** - Progressive JavaScript framework
- **Vuetify** - Material Design component framework
- **MongoDB** - NoSQL database
- **Docker** - Container platform
- **Prometheus** - Monitoring and alerting toolkit
- **Jenkins** - Automation server
- **ArgoCD** - GitOps continuous delivery tool

---

## 📞 Support

For issues, questions, or contributions:
- 📧 Email: support@polls-app.local
- 🐛 Issues: [GitHub Issues](https://github.com/kobi-nesher/pulse-polls/issues)
- 📚 Docs: [Wiki](https://github.com/kobi-nesher/pulse-polls/wiki)

---

**Built with ❤️ for modern DevOps practices**
