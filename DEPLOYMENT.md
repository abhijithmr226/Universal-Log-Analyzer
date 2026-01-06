# 🚀 Deployment Guide - Universal Log Analyzer

## Enterprise-Grade Deployment with ELK Stack & Kubernetes

---

## 📦 Deployment Options

### 1. Docker Compose (Recommended for Development/Testing)
### 2. Kubernetes (Production)
### 3. Standalone (Simple deployment)

---

## 🐳 Docker Compose Deployment

### Prerequisites
- Docker Desktop or Docker Engine (20.10+)
- Docker Compose (v2.0+)
- 8GB RAM minimum
- 20GB disk space

### Quick Start

```powershell
# 1. Build the application image
docker build -t log-analyzer:latest .

# 2. Start all services
docker-compose up -d

# 3. Check status
docker-compose ps

# 4. View logs
docker-compose logs -f log-analyzer-app
```

### Services Started
- **Elasticsearch**: http://localhost:9200 (Log storage)
- **Kibana**: http://localhost:5601 (Visualization)
- **Logstash**: Ports 5044, 5000 (Log processing)
- **Log Analyzer**: http://localhost:8080 (Main app)
- **Filebeat**: (Automatic log shipping)

### Managing Services

```powershell
# Stop all services
docker-compose down

# Stop and remove volumes (clean start)
docker-compose down -v

# Restart specific service
docker-compose restart log-analyzer-app

# View logs for specific service
docker-compose logs -f elasticsearch
```

---

## ☸️ Kubernetes Deployment

### Prerequisites
- Kubernetes cluster (1.24+)
- kubectl configured
- 16GB RAM cluster
- Storage provisioner (for PVCs)

### Deploy to Kubernetes

```powershell
# 1. Create namespace
kubectl apply -f kubernetes/namespace.yaml

# 2. Deploy Elasticsearch
kubectl apply -f kubernetes/elasticsearch.yaml

# 3. Wait for Elasticsearch to be ready
kubectl wait --for=condition=ready pod -l app=elasticsearch -n logging --timeout=300s

# 4. Deploy Logstash
kubectl apply -f kubernetes/logstash.yaml

# 5. Deploy Log Analyzer app
kubectl apply -f kubernetes/deployment.yaml

# 6. Check deployment status
kubectl get all -n logging
```

### Access the Application

```powershell
# Get service URL (LoadBalancer)
kubectl get svc log-analyzer-service -n logging

# Port forward (for testing)
kubectl port-forward -n logging svc/log-analyzer-service 8080:80
```

### Scaling

```powershell
# Scale Log Analyzer pods
kubectl scale deployment log-analyzer -n logging --replicas=5

# Scale Logstash
kubectl scale deployment logstash -n logging --replicas=3
```

### Monitoring

```powershell
# View pod logs
kubectl logs -f deployment/log-analyzer -n logging

# Get pod status
kubectl get pods -n logging -w

# Describe pod for issues
kubectl describe pod <pod-name> -n logging
```

---

## 📊 Elasticsearch Integration

### Automatic Log Indexing

The application automatically indexes logs to Elasticsearch when:
- Files are uploaded via web interface
- Files are detected by the file watcher
- Logs are processed by Logstash

### Index Patterns

```
logs-syslog-YYYY.MM.DD    # Syslog entries
logs-usb-YYYY.MM.DD       # USB events  
logs-network-YYYY.MM.DD   # Network logs
security-alerts-YYYY.MM.DD # Security alerts
```

### Searching Logs via Elasticsearch

```python
from app.elasticsearch_client import ElasticsearchClient

es = ElasticsearchClient()

# Search logs
results = es.search_logs(
    query="failed password",
    log_type="syslog",
    size=100
)

# Get security alerts
alerts = es.get_security_alerts(severity="CRITICAL", limit=50)

# Get statistics
stats = es.get_log_statistics(log_type="network")
```

### Kibana Dashboards

Access Kibana at http://localhost:5601

1. **Create Index Pattern**:
   - Go to Management → Stack Management → Index Patterns
   - Create pattern: `logs-*`
   - Select `@timestamp` as time field

2. **Visualize Data**:
   - Go to Analytics → Discover
   - Select `logs-*` index pattern
   - Create visualizations and dashboards

---

## 🔄 Logstash Pipeline

### How It Works

1. **Input**: Receives logs from:
   - Filebeat (automatic file monitoring)
   - TCP input (port 5000)
   - File input (upload directory)

2. **Filter**: Processes logs:
   - Auto-detects log type
   - Parses with grok patterns
   - Extracts fields
   - Detects security alerts
   - Adds geolocation

3. **Output**: Sends to:
   - Elasticsearch (indexed logs)
   - Security alerts index (alerts only)
   - Stdout (debugging)

### Custom Pipeline Configuration

Edit `logstash/pipeline/logstash.conf` to add custom patterns or filters.

---

## 📁 Automatic Log Monitoring

### File Watcher

The application includes an automatic file watcher that:
- Monitors the `uploads/` directory
- Detects new .log and .txt files
- Auto-detects log type
- Parses and indexes automatically
- Sends to Elasticsearch

### Enable File Watcher

```python
# In run.py or app initialization
from app.log_watcher import start_log_watcher

# Start watcher
watcher = start_log_watcher(app, app.config['UPLOAD_FOLDER'])
```

### How It Works

1. Drop a log file in `uploads/` directory
2. Watcher detects the new file (within 2 seconds)
3. Auto-detects log type (syslog/usb/network)
4. Parses the entire file
5. Indexes to Elasticsearch
6. Creates database entry
7. Available in web interface immediately

---

## 🔐 Security Configuration

### Production Settings

```yaml
# docker-compose.yml
environment:
  - FLASK_ENV=production
  - SECRET_KEY=<random-secret-key>
  - ELASTICSEARCH_AUTH=username:password
```

### Enable Elasticsearch Security

```yaml
# docker-compose.yml - elasticsearch service
environment:
  - xpack.security.enabled=true
  - ELASTIC_PASSWORD=<strong-password>
```

---

## 📈 Performance Tuning

### Elasticsearch

```yaml
# Increase heap size for larger datasets
environment:
  - "ES_JAVA_OPTS=-Xms2g -Xmx2g"
```

### Logstash

```yaml
# Increase workers and batch size
environment:
  - "LS_JAVA_OPTS=-Xms512m -Xmx512m"
# Edit logstash.yml:
  pipeline.workers: 4
  pipeline.batch.size: 250
```

### Flask Application

```python
# Use gunicorn with multiple workers
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--threads", "2"]
```

---

## 🐛 Troubleshooting

### Elasticsearch not starting

```powershell
# Check logs
docker-compose logs elasticsearch

# Increase vm.max_map_count (Linux)
sysctl -w vm.max_map_count=262144

# Windows/Mac: Adjust Docker Desktop memory to 8GB+
```

### Logstash not processing logs

```powershell
# Check Logstash logs
docker-compose logs logstash

# Test pipeline config
docker-compose exec logstash logstash -t -f /usr/share/logstash/pipeline/logstash.conf
```

### Application can't connect to Elasticsearch

```powershell
# Verify Elasticsearch is running
curl http://localhost:9200

# Check network connectivity
docker-compose exec log-analyzer-app ping elasticsearch
```

### Kubernetes pods not starting

```powershell
# Check pod events
kubectl describe pod <pod-name> -n logging

# Check PVC status
kubectl get pvc -n logging

# Verify storage class exists
kubectl get storageclass
```

---

## 📊 Monitoring & Metrics

### Health Checks

```powershell
# Application health
curl http://localhost:8080/

# Elasticsearch health
curl http://localhost:9200/_cluster/health

# Logstash health
curl http://localhost:9600/_node/stats
```

### Logs

```powershell
# Docker Compose
docker-compose logs -f --tail=100 log-analyzer-app

# Kubernetes
kubectl logs -f deployment/log-analyzer -n logging --tail=100
```

---

## 🔄 Backup & Restore

### Backup Elasticsearch Data

```powershell
# Create snapshot repository
curl -X PUT "localhost:9200/_snapshot/backup" -H 'Content-Type: application/json' -d'
{
  "type": "fs",
  "settings": {
    "location": "/backup"
  }
}'

# Create snapshot
curl -X PUT "localhost:9200/_snapshot/backup/snapshot_1?wait_for_completion=true"
```

### Backup Database

```powershell
# Docker Compose
docker-compose exec log-analyzer-app cp /app/instance/logs.db /app/exports/backup.db

# Download
docker cp log-analyzer-flask:/app/exports/backup.db ./backup.db
```

---

## 🚀 Production Checklist

- [ ] Change all default passwords
- [ ] Enable Elasticsearch security
- [ ] Configure SSL/TLS certificates
- [ ] Set up proper firewall rules
- [ ] Configure resource limits (CPU/Memory)
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Configure log rotation
- [ ] Set up automated backups
- [ ] Enable authentication for web interface
- [ ] Configure CORS if needed
- [ ] Set up reverse proxy (nginx/traefik)
- [ ] Configure persistent volumes
- [ ] Test disaster recovery
- [ ] Set up alerting

---

## 📚 Additional Resources

- [Elasticsearch Documentation](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html)
- [Logstash Documentation](https://www.elastic.co/guide/en/logstash/current/index.html)
- [Kubernetes Documentation](https://kubernetes.io/docs/home/)
- [Docker Documentation](https://docs.docker.com/)

---

**Your enterprise-grade log analyzer is ready for deployment! 🎉**
