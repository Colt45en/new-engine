# Deployment Guide

How to deploy the **three-tier World Engine agent system** to production.

---

## 📋 Deployment Options

### 1. Local Development (Recommended Start)

```bash
# Terminal 1: WE Server
cd we_server
pip install -r requirements.txt
uvicorn app:app --reload --port 8081

# Terminal 2: Agent
cd ollama_we_agent
pip install -r requirements.txt
export WE_HTTP=http://localhost:8081
uvicorn app:app --reload --port 8090

# Terminal 3: Ollama (auto-running usually)
ollama serve
```

### 2. Docker Compose (Containerized, Single Machine)

**Best for**: Team development, staging, small production

#### Step 1: Create Dockerfiles

**we_server/Dockerfile**:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 8081

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8081"]
```

**ollama_we_agent/Dockerfile**:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py agent.py tools_*.py kb/ ./

EXPOSE 8090

ENV WE_HTTP=http://we_server:8081
ENV OLLAMA_BASE=http://ollama:11434
ENV KB_DIR=./kb

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8090"]
```

#### Step 2: docker-compose.yml

```yaml
version: "3.9"

services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_HOST=0.0.0.0:11434
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/health"]
      interval: 10s
      timeout: 5s
      retries: 5

  we_server:
    build:
      context: ./we_server
      dockerfile: Dockerfile
    ports:
      - "8081:8081"
    depends_on:
      ollama:
        condition: service_healthy
    environment:
      - PYTHONUNBUFFERED=1
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8081/health"]
      interval: 10s
      timeout: 5s
      retries: 3

  agent:
    build:
      context: ./ollama_we_agent
      dockerfile: Dockerfile
    ports:
      - "8090:8090"
    depends_on:
      - ollama
      - we_server
    environment:
      - WE_HTTP=http://we_server:8081
      - OLLAMA_BASE=http://ollama:11434
      - OLLAMA_MODEL=qwen2.5-coder
      - KB_DIR=./kb
      - TERM_CWD=.
      - PYTHONUNBUFFERED=1
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8090/health"]
      interval: 10s
      timeout: 5s
      retries: 3

volumes:
  ollama_data:
    driver: local
```

#### Step 3: Deploy

```bash
# Pull Ollama image
docker pull ollama/ollama

# Build and start all services
docker-compose up --build

# Or in background
docker-compose up -d --build

# Check status
docker-compose ps

# View logs
docker-compose logs -f agent
```

---

### 3. Kubernetes (Cloud, Scalable)

**Best for**: Large-scale production, multiple users, auto-scaling

#### Step 1: Create Kubernetes Manifests

**k8s/namespace.yaml**:
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: world-engine
```

**k8s/ollama-deployment.yaml**:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ollama
  namespace: world-engine
spec:
  replicas: 1
  selector:
    matchLabels:
      app: ollama
  template:
    metadata:
      labels:
        app: ollama
    spec:
      containers:
      - name: ollama
        image: ollama/ollama:latest
        ports:
        - containerPort: 11434
        resources:
          requests:
            memory: "4Gi"
            cpu: "2"
          limits:
            memory: "8Gi"
            cpu: "4"
        volumeMounts:
        - name: ollama-data
          mountPath: /root/.ollama
      volumes:
      - name: ollama-data
        persistentVolumeClaim:
          claimName: ollama-pvc

---
apiVersion: v1
kind: Service
metadata:
  name: ollama
  namespace: world-engine
spec:
  selector:
    app: ollama
  ports:
  - port: 11434
    targetPort: 11434
  type: ClusterIP

---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: ollama-pvc
  namespace: world-engine
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 50Gi
```

**k8s/we-server-deployment.yaml**:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: we-server
  namespace: world-engine
spec:
  replicas: 2
  selector:
    matchLabels:
      app: we-server
  template:
    metadata:
      labels:
        app: we-server
    spec:
      containers:
      - name: we-server
        image: we-server:latest
        imagePullPolicy: Always
        ports:
        - containerPort: 8081
        env:
        - name: PYTHONUNBUFFERED
          value: "1"
        resources:
          requests:
            memory: "2Gi"
            cpu: "1"
          limits:
            memory: "4Gi"
            cpu: "2"
        livenessProbe:
          httpGet:
            path: /health
            port: 8081
          initialDelaySeconds: 10
          periodSeconds: 10

---
apiVersion: v1
kind: Service
metadata:
  name: we-server
  namespace: world-engine
spec:
  selector:
    app: we-server
  ports:
  - port: 8081
    targetPort: 8081
  type: ClusterIP
```

**k8s/agent-deployment.yaml**:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: agent
  namespace: world-engine
spec:
  replicas: 3
  selector:
    matchLabels:
      app: agent
  template:
    metadata:
      labels:
        app: agent
    spec:
      containers:
      - name: agent
        image: agent:latest
        imagePullPolicy: Always
        ports:
        - containerPort: 8090
        env:
        - name: WE_HTTP
          value: "http://we-server:8081"
        - name: OLLAMA_BASE
          value: "http://ollama:11434"
        - name: OLLAMA_MODEL
          value: "qwen2.5-coder"
        - name: PYTHONUNBUFFERED
          value: "1"
        resources:
          requests:
            memory: "1Gi"
            cpu: "0.5"
          limits:
            memory: "2Gi"
            cpu: "1"
        livenessProbe:
          httpGet:
            path: /health
            port: 8090
          initialDelaySeconds: 10
          periodSeconds: 10

---
apiVersion: v1
kind: Service
metadata:
  name: agent
  namespace: world-engine
spec:
  selector:
    app: agent
  ports:
  - port: 8090
    targetPort: 8090
  type: LoadBalancer  # Or NodePort for internal
```

**k8s/ingress.yaml**:
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: world-engine-ingress
  namespace: world-engine
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
  - hosts:
    - api.worldengine.local
    secretName: worldengine-tls
  rules:
  - host: api.worldengine.local
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: agent
            port:
              number: 8090
```

#### Step 2: Deploy to Kubernetes

```bash
# Create namespace
kubectl apply -f k8s/namespace.yaml

# Deploy all services
kubectl apply -f k8s/

# Check status
kubectl -n world-engine get pods
kubectl -n world-engine get svc

# View logs
kubectl -n world-engine logs -f deployment/agent

# Port-forward for local testing
kubectl -n world-engine port-forward svc/agent 8090:8090
```

---

## 🔄 CI/CD Pipeline (GitHub Actions)

**Example .github/workflows/deploy.yml**:

```yaml
name: Build & Deploy

on:
  push:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Build Docker images
      run: |
        docker build -t we-server:latest ./we_server
        docker build -t agent:latest ./ollama_we_agent
    
    - name: Push to registry
      run: |
        docker tag we-server:latest ${{ secrets.REGISTRY }}/we-server:latest
        docker tag agent:latest ${{ secrets.REGISTRY }}/agent:latest
        docker push ${{ secrets.REGISTRY }}/we-server:latest
        docker push ${{ secrets.REGISTRY }}/agent:latest
    
    - name: Deploy to K8s
      run: |
        kubectl set image deployment/we-server we-server=${{ secrets.REGISTRY }}/we-server:latest -n world-engine
        kubectl set image deployment/agent agent=${{ secrets.REGISTRY }}/agent:latest -n world-engine
```

---

## 🔍 Monitoring & Observability

### Logs

```bash
# Docker Compose
docker-compose logs -f agent
docker-compose logs -f we_server

# Kubernetes
kubectl -n world-engine logs -f deployment/agent
kubectl -n world-engine logs -f deployment/we-server
```

### Health Checks

```bash
# Agent
curl http://localhost:8090/health

# WE Server
curl http://localhost:8081/health

# Ollama
curl http://localhost:11434/api/health
```

### Metrics (Prometheus)

Add to requirements.txt:
```
prometheus-client
```

Expose metrics at `/metrics`:
```python
from prometheus_client import Counter, Histogram, start_http_server

request_count = Counter('agent_requests_total', 'Total requests')
request_duration = Histogram('agent_request_duration_seconds', 'Request duration')

@app.post("/ask")
def ask(req):
    with request_duration.time():
        request_count.inc()
        # ... process request
```

### Alerting

Example Prometheus alert (prometheus.yml):
```yaml
alerts:
- alert: AgentDown
  expr: up{job="agent"} == 0
  for: 1m
  annotations:
    summary: "Agent server is down"

- alert: HighLatency
  expr: histogram_quantile(0.95, agent_request_duration_seconds) > 5
  annotations:
    summary: "Agent requests slow"
```

---

## 🔒 Security Checklist

- [ ] Use HTTPS (Ingress with TLS)
- [ ] Restrict service access (NetworkPolicy)
- [ ] Rotate API keys / secrets regularly
- [ ] Audit terminal command logs (approvals)
- [ ] Rate-limit public endpoints
- [ ] Scan Docker images for vulnerabilities
- [ ] Use secrets management (K8s Secrets, Vault)
- [ ] Log all tool invocations
- [ ] Isolate Ollama to private network (not public)

**Example NetworkPolicy (K8s)**:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: world-engine-policy
  namespace: world-engine
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: world-engine
```

---

## 💾 Backup & Recovery

### Docker Compose

```bash
# Backup Ollama data
docker-compose exec ollama tar czf - /root/.ollama > ollama_backup.tar.gz

# Restore
docker-compose exec ollama tar xzf - < ollama_backup.tar.gz
```

### Kubernetes

```bash
# Backup PVC
kubectl -n world-engine get pvc
kubectl -n world-engine exec -it <pod> -- tar czf /tmp/backup.tar.gz /root/.ollama
kubectl cp world-engine/<pod>:/tmp/backup.tar.gz ./backup.tar.gz

# Restore
kubectl cp ./backup.tar.gz world-engine/<pod>:/tmp/
kubectl -n world-engine exec -it <pod> -- tar xzf /tmp/backup.tar.gz
```

---

## 🚀 Performance Tuning

### Ollama

```bash
# Use GPU (if available)
export CUDA_VISIBLE_DEVICES=0
ollama serve

# Set model concurrency
OLLAMA_NUM_PARALLEL=4 ollama serve

# Set context window
OLLAMA_CONTEXT_WINDOW=2048 ollama serve
```

### WE Server

```yaml
# docker-compose.yml
we_server:
  environment:
    - TORCH_NUM_THREADS=4
    - CUDA_VISIBLE_DEVICES=0
```

### Agent

Increase replicas for load distribution:
```yaml
# K8s: increase replicas
replicas: 5
```

---

## 📈 Scaling

### Horizontal (More Servers)

```yaml
# K8s: Scale agent
kubectl -n world-engine scale deployment agent --replicas=10

# Docker Compose: Not built-in, use Swarm
docker swarm init
docker service create --replicas 3 ...
```

### Vertical (Bigger Resources)

```yaml
# K8s: Increase resources
resources:
  limits:
    memory: "8Gi"
    cpu: "4"
```

---

## ✅ Deployment Checklist

### Pre-Deployment
- [ ] All tests pass
- [ ] Docker images build successfully
- [ ] Environment variables configured
- [ ] Database migrations run
- [ ] Secrets securely stored
- [ ] Health checks defined

### Deployment
- [ ] Services start in correct order (dependencies)
- [ ] Health checks pass
- [ ] Logs show no errors
- [ ] Endpoints respond
- [ ] Integration tests pass

### Post-Deployment
- [ ] Monitor error rates
- [ ] Check latency
- [ ] Review logs
- [ ] Verify backups
- [ ] Document any changes

---

**Deployment complete!** Choose your deployment method and go live. 🚀

See [README.md](./README.md) and [SETUP.md](./SETUP.md) for more details.
