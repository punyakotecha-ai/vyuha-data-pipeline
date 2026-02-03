# RAG Pipeline - Docker & Azure Deployment Guide

## Local Development with Docker Compose

### Prerequisites
- Docker and Docker Compose installed
- Python 3.11+
- Git

### Setup

1. **Clone and navigate to project:**
   ```bash
   cd rag-pipeline
   ```

2. **Create .env file for local development:**
   ```bash
   cp .env.example .env
   ```

3. **Build and start services:**
   ```bash
   docker-compose up -d
   ```

4. **Access services:**
   - FastAPI API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Redis Commander: http://localhost:8081
   - Qdrant Dashboard: http://localhost:6333/dashboard

5. **View logs:**
   ```bash
   docker-compose logs -f api
   docker-compose logs -f redis
   docker-compose logs -f qdrant
   ```

6. **Stop services:**
   ```bash
   docker-compose down
   ```

## Azure Container Apps Deployment

### Prerequisites
- Azure CLI installed
- Azure subscription
- GitHub repository with secrets configured
- Docker Hub or Azure Container Registry account

### Azure Secrets Setup

Configure these secrets in your GitHub repository (Settings → Secrets and variables → Actions):

```
AZURE_CREDENTIALS          # Azure service principal JSON
AZURE_REGISTRY_NAME        # Azure Container Registry name
AZURE_REGISTRY_USERNAME    # ACR username
AZURE_REGISTRY_PASSWORD    # ACR password
AZURE_RESOURCE_GROUP       # Azure resource group name
AZURE_REGION              # Azure region (e.g., eastus)
REDIS_URL                 # Azure Redis connection string
QDRANT_URL                # Qdrant service URL
API_KEY                   # API authentication key
QDRANT_API_KEY            # Qdrant API key
DEPLOYMENT_URL            # Deployed app URL
SLACK_WEBHOOK_URL         # (Optional) Slack notifications
```

### Create Azure Resources

```bash
# Login to Azure
az login

# Create resource group
az group create \
  --name rag-pipeline-rg \
  --location eastus

# Create Container Registry
az acr create \
  --resource-group rag-pipeline-rg \
  --name ragpipelineacr \
  --sku Basic

# Create Container Apps Environment
az containerapp env create \
  --name rag-pipeline-env \
  --resource-group rag-pipeline-rg \
  --location eastus

# Create Azure Cache for Redis
az redis create \
  --name rag-pipeline-redis \
  --resource-group rag-pipeline-rg \
  --location eastus \
  --sku Basic \
  --vm-size c0
```

### Deploy via GitHub Actions

1. **Push to main branch:**
   ```bash
   git push origin main
   ```

2. **Monitor deployment:**
   - Go to GitHub Actions tab
   - Watch "Deploy to Azure Container Apps" workflow
   - Check Azure Portal for resource deployment

3. **Verify deployment:**
   ```bash
   # Get deployed app URL
   az containerapp show \
     --name rag-pipeline-app \
     --resource-group rag-pipeline-rg \
     --query properties.configuration.ingress.fqdn \
     --output tsv
   
   # Test health endpoint
   curl https://<your-app-url>/health
   ```

## Environment Variables

### Local Development (.env)
```env
# Redis
REDIS_URL=redis://redis:6379
REDIS_PASSWORD=redis_password

# Qdrant
QDRANT_URL=http://qdrant:6333
QDRANT_API_KEY=qdrant_api_key

# Application
API_KEY=your-api-key
DATABASE_URL=postgresql://user:password@db:5432/rag_pipeline
PYTHONUNBUFFERED=1
```

### Azure Deployment
Use GitHub secrets and pass via environment variables in the workflow.

## Docker Image Details

### Multi-stage Build
- **Builder stage:** Compiles dependencies (smaller runtime image)
- **Runtime stage:** Minimal Python 3.11-slim base
- **Health checks:** Built-in for container orchestration
- **Exposed port:** 8000 (FastAPI)

### Image Size Optimization
- Builder pattern reduces final image size by ~60%
- Alpine-based Redis and Qdrant images
- Only runtime dependencies in production image

## Service Architecture

```
┌─────────────────────────────────────────┐
│        FastAPI Application              │
│     (Port 8000, Uvicorn)                │
└────────────────────────────────────────┘
           ↓              ↓
    ┌──────────────┐  ┌──────────────┐
    │    Redis     │  │   Qdrant     │
    │  Task Queue  │  │  Vector DB   │
    │  (6379)      │  │  (6333)      │
    └──────────────┘  └──────────────┘
```

## Monitoring & Logs

### Local Development
```bash
# Watch API logs
docker-compose logs -f api

# Check Redis health
docker exec rag-pipeline-redis redis-cli ping

# Check Qdrant health
curl http://localhost:6333/health
```

### Azure Container Apps
```bash
# Stream logs
az containerapp logs show \
  --name rag-pipeline-app \
  --resource-group rag-pipeline-rg \
  --follow

# View metrics
az monitor metrics list \
  --resource /subscriptions/<sub-id>/resourceGroups/rag-pipeline-rg/providers/Microsoft.App/containerApps/rag-pipeline-app
```

## Scaling

### Local Docker
```bash
# Scale API containers
docker-compose up -d --scale api=3
```

### Azure Container Apps
```bash
# Update replica count
az containerapp update \
  --name rag-pipeline-app \
  --resource-group rag-pipeline-rg \
  --min-replicas 2 \
  --max-replicas 5
```

## Troubleshooting

### Container won't start
```bash
# Check logs
docker-compose logs api

# Verify image
docker images | grep rag-pipeline

# Rebuild
docker-compose build --no-cache api
```

### Redis connection failed
```bash
# Test Redis
docker exec rag-pipeline-redis redis-cli -a redis_password ping

# Check network
docker network inspect rag-network
```

### Qdrant health check failing
```bash
# Test endpoint
curl -v http://localhost:6333/health

# Check Qdrant logs
docker-compose logs qdrant
```

## Cleanup

### Local
```bash
# Stop and remove all services
docker-compose down -v

# Remove images
docker-compose down --rmi all
```

### Azure
```bash
# Delete resource group (removes all resources)
az group delete --name rag-pipeline-rg --yes
```
