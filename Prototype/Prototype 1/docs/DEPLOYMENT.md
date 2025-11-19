# CardVision AI - Deployment Guide

## Prerequisites

- Python 3.8+
- Docker (optional)
- CUDA-compatible GPU (optional, for faster inference)
- Webcam or camera device

## Local Deployment

### 1. Clone Repository

```bash
git clone <repository-url>
cd CardVision-AI
```

### 2. Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Prepare Dataset

```bash
# Run data preparation
python scripts/prepare_data.py
```

### 4. Train Model

```bash
# Train the model
python scripts/train_model.py
```

### 5. Start Application

```bash
# Start the server
python main.py
```

The application will be available at `http://localhost:8000`

## Docker Deployment

### 1. Build Docker Image

```bash
docker build -t cardvision-ai .
```

### 2. Run Container

```bash
# Basic run
docker run -p 8000:8000 cardvision-ai

# With volume mounts
docker run -p 8000:8000 \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/data:/app/data \
  cardvision-ai
```

### 3. Docker Compose

```bash
# Start with docker-compose
docker-compose up --build

# Start with GPU support
docker-compose --profile gpu up --build

# Run in background
docker-compose up -d --build
```

## Cloud Deployment

### AWS EC2

1. **Launch EC2 Instance**
   - Choose Ubuntu 20.04 LTS
   - Select instance type (t3.medium or larger)
   - Configure security group (open port 8000)

2. **Install Dependencies**
   ```bash
   sudo apt update
   sudo apt install python3-pip docker.io docker-compose
   ```

3. **Deploy Application**
   ```bash
   git clone <repository-url>
   cd CardVision-AI
   docker-compose up -d --build
   ```

### Google Cloud Platform

1. **Create Compute Engine Instance**
   - Choose Ubuntu 20.04 LTS
   - Select machine type (e2-medium or larger)
   - Enable HTTP/HTTPS traffic

2. **Deploy with Docker**
   ```bash
   # Install Docker
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   
   # Deploy application
   git clone <repository-url>
   cd CardVision-AI
   docker-compose up -d --build
   ```

### Azure

1. **Create Virtual Machine**
   - Choose Ubuntu 20.04 LTS
   - Select size (Standard_B2s or larger)
   - Configure network security group

2. **Deploy Application**
   ```bash
   # Install Docker
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   
   # Deploy application
   git clone <repository-url>
   cd CardVision-AI
   docker-compose up -d --build
   ```

## Kubernetes Deployment

### 1. Create Deployment YAML

```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cardvision-ai
spec:
  replicas: 3
  selector:
    matchLabels:
      app: cardvision-ai
  template:
    metadata:
      labels:
        app: cardvision-ai
    spec:
      containers:
      - name: cardvision-ai
        image: cardvision-ai:latest
        ports:
        - containerPort: 8000
        env:
        - name: MODEL_PATH
          value: "models/card_detection.pt"
        - name: CONFIDENCE_THRESHOLD
          value: "0.5"
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
---
apiVersion: v1
kind: Service
metadata:
  name: cardvision-ai-service
spec:
  selector:
    app: cardvision-ai
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

### 2. Deploy to Kubernetes

```bash
# Apply deployment
kubectl apply -f k8s-deployment.yaml

# Check deployment status
kubectl get deployments
kubectl get services
```

## Production Configuration

### Environment Variables

```bash
# Production environment variables
MODEL_PATH=models/card_detection.pt
CONFIDENCE_THRESHOLD=0.5
NMS_THRESHOLD=0.4
MAX_DETECTIONS=100
HOST=0.0.0.0
PORT=8000
WORKERS=4
LOG_LEVEL=INFO
DEBUG=false
```

### Nginx Configuration

```nginx
# nginx.conf
upstream cardvision-ai {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}

server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://cardvision-ai;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /ws {
        proxy_pass http://cardvision-ai;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### SSL Configuration

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

## Monitoring and Logging

### Application Monitoring

```python
# Add to main.py
import psutil
import time

def monitor_system():
    while True:
        cpu_percent = psutil.cpu_percent()
        memory_percent = psutil.virtual_memory().percent
        logger.info(f"CPU: {cpu_percent}%, Memory: {memory_percent}%")
        time.sleep(60)
```

### Log Aggregation

```yaml
# docker-compose.monitoring.yml
version: '3.8'
services:
  cardvision-ai:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./logs:/app/logs
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:7.15.0
    environment:
      - discovery.type=single-node
    ports:
      - "9200:9200"

  kibana:
    image: docker.elastic.co/kibana/kibana:7.15.0
    ports:
      - "5601:5601"
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
```

### Health Checks

```bash
# Add health check script
#!/bin/bash
# health-check.sh

response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health)

if [ $response -eq 200 ]; then
    echo "Health check passed"
    exit 0
else
    echo "Health check failed"
    exit 1
fi
```

## Backup and Recovery

### Model Backup

```bash
# Backup trained model
tar -czf model-backup-$(date +%Y%m%d).tar.gz models/

# Restore model
tar -xzf model-backup-20231201.tar.gz
```

### Data Backup

```bash
# Backup dataset
tar -czf dataset-backup-$(date +%Y%m%d).tar.gz Datasets/

# Backup logs
tar -czf logs-backup-$(date +%Y%m%d).tar.gz logs/
```

### Automated Backup

```bash
# Add to crontab
0 2 * * * /path/to/backup-script.sh
```

## Security Considerations

### Firewall Configuration

```bash
# UFW configuration
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 8000/tcp
sudo ufw enable
```

### API Security

```python
# Add API key authentication
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer

security = HTTPBearer()

def verify_api_key(token: str = Depends(security)):
    if token.credentials != "your-api-key":
        raise HTTPException(status_code=401, detail="Invalid API key")
    return token
```

### Input Validation

```python
# Add input validation
from pydantic import validator

class PredictionRequest(BaseModel):
    image: str
    
    @validator('image')
    def validate_image(cls, v):
        if len(v) > 10 * 1024 * 1024:  # 10MB limit
            raise ValueError('Image too large')
        return v
```

## Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   # Find process using port
   sudo lsof -i :8000
   
   # Kill process
   sudo kill -9 <PID>
   ```

2. **Permission denied**
   ```bash
   # Fix permissions
   sudo chown -R $USER:$USER /path/to/app
   chmod +x scripts/*.py
   ```

3. **Out of memory**
   ```bash
   # Check memory usage
   free -h
   
   # Increase swap
   sudo fallocate -l 2G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   ```

### Log Analysis

```bash
# Check application logs
tail -f logs/api.log

# Check system logs
sudo journalctl -u your-service

# Check Docker logs
docker logs cardvision-ai
```

### Performance Tuning

```bash
# Optimize system
echo 'vm.swappiness=10' >> /etc/sysctl.conf
echo 'vm.vfs_cache_pressure=50' >> /etc/sysctl.conf
sysctl -p
```

## Maintenance

### Regular Maintenance Tasks

1. **Update dependencies**
   ```bash
   pip install --upgrade -r requirements.txt
   ```

2. **Clean logs**
   ```bash
   find logs/ -name "*.log" -mtime +7 -delete
   ```

3. **Monitor disk space**
   ```bash
   df -h
   du -sh models/ logs/ data/
   ```

4. **Check system resources**
   ```bash
   htop
   nvidia-smi  # If using GPU
   ```

### Updates

```bash
# Update application
git pull origin main
docker-compose down
docker-compose up --build -d
```

This deployment guide provides comprehensive instructions for deploying CardVision AI in various environments, from local development to production cloud deployments.



