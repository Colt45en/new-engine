# WE Agent Runtime - Deployment Guide

Production-ready deployment options for the World Engine Agent Runtime.

---

## Option 1: Local Development (Windows)

### Requirements
- Python 3.9+
- pip
- OpenAI API key

### Setup

```powershell
# Clone/navigate to project
cd C:\Users\colte\new-engine\we_agent_runtime

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Set API key
$env:OPENAI_API_KEY = "sk-..."
$env:OPENAI_MODEL = "gpt-4o"

# Add docs (optional)
mkdir kb
Copy-Item ..\docs\ARCHITECTURE.md kb\
Copy-Item ..\SETUP.md kb\

# Run server
python app.py
```

Server will run on `http://localhost:8090`

**For VS Code Launch**:

Create `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Agent Runtime",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/we_agent_runtime/app.py",
      "console": "integratedTerminal",
      "env": {
        "OPENAI_API_KEY": "sk-...",
        "OPENAI_MODEL": "gpt-4o"
      }
    }
  ]
}
```

Then: F5 to run with debugger.

---

## Option 2: Docker Container (Single Service)

### Dockerfile

Create `we_agent_runtime/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app code
COPY . .

# Expose port
EXPOSE 8090

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import httpx; httpx.get('http://localhost:8090/health')" || exit 1

# Run server
CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8090"]
```

### Build & Run

```bash
# Build image
docker build -t we-agent-runtime:latest -f we_agent_runtime/Dockerfile .

# Run container
docker run -d \
  --name we-agent \
  -p 8090:8090 \
  -e OPENAI_API_KEY=sk-... \
  -e OPENAI_MODEL=gpt-4o \
  -v "$(pwd)/we_agent_runtime/kb:/app/kb" \
  we-agent-runtime:latest

# Check logs
docker logs -f we-agent

# Test
curl http://localhost:8090/health
```

### Docker Compose (All Services)

Create `docker-compose.yml` at project root:

```yaml
version: "3.9"

services:
  # Agent Runtime
  agent:
    build:
      context: .
      dockerfile: we_agent_runtime/Dockerfile
    container_name: we-agent
    ports:
      - "8090:8090"
    environment:
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      OPENAI_MODEL: ${OPENAI_MODEL:-gpt-4o}
      WE_LOCAL: ${WE_LOCAL:-0}
      WE_HTTP: ${WE_HTTP:-http://we-server:8080}
    volumes:
      - ./we_agent_runtime/kb:/app/kb
    networks:
      - we-network
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8090/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 5s

  # FastAPI Backend
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: we-backend
    ports:
      - "8000:8000"
    environment:
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      AGENT_URL: http://agent:8090
      DATABASE_URL: postgresql://user:pass@postgres:5432/we_db
    depends_on:
      agent:
        condition: service_healthy
      postgres:
        condition: service_healthy
    networks:
      - we-network
    restart: unless-stopped

  # Next.js Frontend
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: we-frontend
    ports:
      - "3000:3000"
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:8000
      NEXT_PUBLIC_AGENT_URL: http://localhost:8090
    depends_on:
      - backend
    networks:
      - we-network
    restart: unless-stopped

  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    container_name: we-postgres
    environment:
      POSTGRES_USER: we_user
      POSTGRES_PASSWORD: we_password
      POSTGRES_DB: we_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - we-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U we_user"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

volumes:
  postgres_data:

networks:
  we-network:
    driver: bridge
```

### .env file

Create `.env` in project root:

```bash
# OpenAI
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o

# World Engine
WE_LOCAL=0
WE_HTTP=http://we-server:8080

# Database (if using PostgreSQL)
POSTGRES_USER=we_user
POSTGRES_PASSWORD=we_password
POSTGRES_DB=we_db
```

### Run Full Stack

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f agent

# Stop all
docker-compose down
```

---

## Option 3: Kubernetes Deployment

### Prerequisites
- kubectl
- Docker registry (Docker Hub, ECR, etc.)
- Kubernetes cluster (minikube, EKS, GKE, etc.)

### Image Build & Push

```bash
# Build and push to Docker Hub
docker build -t yourusername/we-agent-runtime:1.0.0 -f we_agent_runtime/Dockerfile .
docker push yourusername/we-agent-runtime:1.0.0
```

### Kubernetes Manifests

Create `k8s/agent-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: we-agent
  namespace: default
spec:
  replicas: 2  # Auto-scale with HPA
  selector:
    matchLabels:
      app: we-agent
  template:
    metadata:
      labels:
        app: we-agent
    spec:
      containers:
      - name: agent
        image: yourusername/we-agent-runtime:1.0.0
        imagePullPolicy: IfNotPresent
        ports:
        - containerPort: 8090
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: openai-secret
              key: api-key
        - name: OPENAI_MODEL
          value: "gpt-4o"
        resources:
          requests:
            cpu: "250m"
            memory: "512Mi"
          limits:
            cpu: "500m"
            memory: "1Gi"
        livenessProbe:
          httpGet:
            path: /health
            port: 8090
          initialDelaySeconds: 10
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /health
            port: 8090
          initialDelaySeconds: 5
          periodSeconds: 10
        volumeMounts:
        - name: kb
          mountPath: /app/kb
      volumes:
      - name: kb
        configMap:
          name: agent-kb
---
apiVersion: v1
kind: Service
metadata:
  name: we-agent-service
spec:
  selector:
    app: we-agent
  type: LoadBalancer
  ports:
  - protocol: TCP
    port: 8090
    targetPort: 8090
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: we-agent-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: we-agent
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### Deploy to Kubernetes

```bash
# Create secret for API key
kubectl create secret generic openai-secret \
  --from-literal=api-key=sk-your-key-here

# Create ConfigMap for KB
kubectl create configmap agent-kb \
  --from-file=we_agent_runtime/kb/

# Apply manifests
kubectl apply -f k8s/agent-deployment.yaml

# Check deployment
kubectl get pods -l app=we-agent
kubectl logs -f deployment/we-agent

# Port-forward for testing
kubectl port-forward svc/we-agent-service 8090:8090

# Scale manually if needed
kubectl scale deployment we-agent --replicas=5

# Delete
kubectl delete -f k8s/agent-deployment.yaml
```

---

## Option 4: Serverless (AWS Lambda)

### Using Mangum (ASGI Adapter)

```bash
pip install mangum
```

Create `lambda_handler.py`:

```python
from mangum import Mangum
from app import app

handler = Mangum(app, lifespan="off")
```

### Package for Lambda

```bash
pip install -r requirements.txt -t package/
cp app.py package/
cp tools_*.py package/
cp agent.py package/
cp lambda_handler.py package/
cd package && zip -r ../lambda.zip . && cd ..
```

### Deploy to Lambda

```bash
aws lambda create-function \
  --function-name we-agent-runtime \
  --runtime python3.11 \
  --role arn:aws:iam::ACCOUNT:role/lambda-role \
  --handler lambda_handler.handler \
  --zip-file fileb://lambda.zip \
  --environment Variables={OPENAI_API_KEY=sk-...} \
  --timeout 60 \
  --memory-size 512
```

### Expose via API Gateway

```bash
aws apigateway create-rest-api \
  --name "WE Agent API" \
  --description "World Engine Agent Runtime"
```

---

## Option 5: Cloud Platform (Heroku, Railway, Render)

### Heroku

Create `Procfile`:

```
web: gunicorn -w 4 -k uvicorn.workers.UvicornWorker app:app
```

Create `runtime.txt`:

```
python-3.11.8
```

Deploy:

```bash
heroku login
heroku create we-agent-runtime
heroku config:set OPENAI_API_KEY=sk-...
git push heroku main
heroku logs -t
```

### Railway.app

```bash
# Install Railway CLI
npm i -g @railway/cli

# Login and init
railway login
railway init

# Deploy
railway up
```

### Render.com

1. Push code to GitHub
2. New "Web Service" on Render.com
3. Connect GitHub repo
4. Set environment variables (OPENAI_API_KEY)
5. Deploy

---

## Production Best Practices

### Security

- [ ] **HTTPS only**: Use TLS/SSL certificates
- [ ] **API rate limiting**: 30-60 req/min per IP
- [ ] **CORS**: Restrict to known domains
- [ ] **API key rotation**: Change monthly
- [ ] **Secret management**: Use env vars, not code
- [ ] **Input validation**: Sanitize all user input
- [ ] **Logging**: Don't log sensitive data
- [ ] **Firewalls**: Restrict network access

### Performance

- [ ] **Caching**: Cache KB searches, WE calls
- [ ] **Connection pooling**: Reuse HTTP/DB connections
- [ ] **Load balancing**: Multiple agent instances
- [ ] **CDN**: For static assets (frontend)
- [ ] **Compression**: gzip responses

### Reliability

- [ ] **Health checks**: Endpoint for load balancer
- [ ] **Graceful shutdown**: Handle SIGTERM
- [ ] **Retry logic**: For external API calls
- [ ] **Circuit breaker**: Stop calling failed services
- [ ] **Monitoring**: Prometheus/Datadog metrics
- [ ] **Alerting**: Slack/PagerDuty for issues
- [ ] **Backup**: KB and logs stored safely
- [ ] **Recovery**: Can restart without data loss

### Testing

- [ ] **Unit tests**: Agent loop, tools
- [ ] **Integration tests**: Agent + OpenAI
- [ ] **Load tests**: 100 concurrent requests
- [ ] **Security tests**: SQL injection, XSS, etc.
- [ ] **Smoke tests**: After deployment

### Monitoring Template

```bash
# Health endpoint response time
curl -w "@curl-format.txt" http://localhost:8090/health

# Agent endpoint latency
curl -X POST http://localhost:8090/ask \
  -H "Content-Type: application/json" \
  -d '{"message":"test"}' \
  -w "@curl-format.txt"
```

---

## Troubleshooting Deployment

### "OPENAI_API_KEY not set"
- Docker: Use `-e` flag or env file
- K8s: Use secrets
- Serverless: Set via dashboard
- Verify: `docker exec <container> env | grep OPENAI`

### "Port already in use"
- Find process: `lsof -i :8090` (Mac/Linux) or `netstat -ano | findstr :8090` (Windows)
- Kill it: `kill -9 <PID>` or Docker restart

### "Out of memory"
- Increase resource limits: `-m 1G` for Docker
- K8s: Adjust `limits.memory`
- Reduce KB size or use chunking

### "Slow responses"
- Check OpenAI API status
- Monitor network latency to OpenAI
- Cache frequently requested docs
- Increase timeout to 120s

### "High error rate"
- Check logs: `docker logs <container>`
- Verify API key is valid
- Check KB files exist
- Test manually: `curl http://localhost:8090/ask`

---

## Scaling Strategy

### Horizontal Scaling

```
Load Balancer (nginx/HAProxy)
    ↓
   [Agent 1] [Agent 2] [Agent 3]
    ↓ ↓ ↓
Shared KB Cache (Redis)
```

Each agent instance:
- Uses shared KB (no duplication)
- Calls same OpenAI API
- Instances can be added/removed dynamically

### Vertical Scaling

```
Single Agent (4 CPU, 8GB RAM)
- Handles ~1000 concurrent requests
- Process 1 request per 2 seconds
- Daily capacity: ~40K requests
```

If you exceed this, add more instances instead of making single instance bigger.

---

## Rollback Strategy

```bash
# Keep previous version running
docker run -d --name we-agent-old we-agent-runtime:0.9.0

# Route traffic to old version if new breaks
docker inspect we-agent | grep '"IPAddress"'
# Update load balancer to point to old instance IP

# Test new version separately
docker run -d --name we-agent-staging -p 8091:8090 we-agent-runtime:1.0.0
curl http://localhost:8091/health

# Switch traffic when confident
# Delete old container: docker rm we-agent-old
```

---

## Cost Estimation

| Component | Use Case | Cost |
|-----------|----------|------|
| OpenAI API | 1000 req/day | $1-5/month |
| Docker image | Hosting | Free (registry) |
| Server (1 instance) | Always-on | $10-50/month |
| Load balancer | Multiple instances | $10-20/month |
| Kubernetes | Managed cluster | $50-200/month |
| **Total (small)** | MVP, dev | **$20/month** |
| **Total (prod)** | 10K req/day | **$100-300/month** |

---

**Ready to deploy?** Choose an option above and follow the steps.

Questions? Check [INTEGRATION.md](INTEGRATION.md) or [README.md](README.md).
