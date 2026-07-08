# Enterprise AI RAG Platform

A production-oriented, microservices-based Retrieval-Augmented Generation (RAG) platform
integrating **Pinecone** as the vector database, built with FastAPI, Docker, Kubernetes,
and Terraform.

## Architecture

```
Client -> API Gateway -> Auth Service (JWT)
                       -> Ingestion Service -> Chunking Service -> Embedding Service -> Pinecone
                       -> Retrieval Service -> Pinecone -> Embedding Service (query embed)
                       -> LLM Service -> Retrieval Service -> Anthropic/OpenAI
                       -> Notification Service
Monitoring Service polls /health on every service and exposes /metrics for Prometheus
```

| Service | Port | Responsibility |
|---|---|---|
| api-gateway | 8000 | Single entry point, auth verification, request routing |
| auth-service | 8001 | JWT login/verification |
| ingestion-service | 8002 | Upload handling, text extraction, pipeline orchestration |
| chunking-service | 8003 | Recursive text splitting |
| embedding-service | 8004 | Embedding generation + Pinecone upsert |
| retrieval-service | 8005 | Query embedding + Pinecone similarity search |
| llm-service | 8006 | RAG prompt construction + LLM generation (Anthropic/OpenAI) |
| notification-service | 8007 | Webhook/log notifications on pipeline events |
| monitoring-service | 8008 | Aggregated health checks + Prometheus metrics |

## Quick Start (Docker Compose)

```bash
cp .env.example .env
# edit .env and set PINECONE_API_KEY, OPENAI_API_KEY or ANTHROPIC_API_KEY

docker compose up --build
```

Then:

```bash
# 1. Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# 2. Ingest a document
curl -X POST http://localhost:8000/api/v1/documents/ingest \
  -H "Authorization: Bearer <TOKEN>" \
  -F "file=@./some-document.pdf" \
  -F "tenant_id=tenant-default"

# 3. Ask a question (RAG)
curl -X POST http://localhost:8000/api/v1/query \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"query": "What does this document say about X?"}'
```

## Pinecone Setup

1. Create a Pinecone account and API key at https://www.pinecone.io
2. Set `PINECONE_API_KEY` in `.env`
3. The index (`PINECONE_INDEX_NAME`, default `enterprise-rag-index`) is
   auto-created on first embedding-service startup with the configured
   `EMBEDDING_DIMENSIONS` (1536 for `text-embedding-3-small`, 384 for the
   local `all-MiniLM-L6-v2` fallback).
4. Vectors are namespaced per `tenant_id` for multi-tenant isolation, and
   metadata filters additionally enforce `tenant_id` on every query.

## Local Development (without Docker)

```bash
python -m venv venv && source venv/bin/activate
pip install -r common/requirements.txt
pip install -r services/embedding-service/requirements.txt
export PYTHONPATH=$(pwd)
uvicorn app.main:app --app-dir services/embedding-service --port 8004 --reload
```

Repeat per service, or use `docker compose up` for the full stack.

## Testing

```bash
pip install -r tests/requirements-test.txt -r common/requirements.txt
pytest tests/ -v
```

## Deployment

- **Kubernetes**: manifests in `infrastructure/kubernetes/` (namespace, configmap,
  secrets template, deployments/services, PVC, ingress, HPA).
- **Terraform**: `infrastructure/terraform/` provisions the EKS cluster, VPC, ECR
  repos, Secrets Manager entries, and the Pinecone serverless index itself.
- **CI/CD**: `.github/workflows/ci-cd.yml` runs tests, builds/pushes per-service
  Docker images to ECR, and deploys to EKS on merge to `main`.

## Repository Structure

See `docs/ARCHITECTURE.md` for a full breakdown of design decisions, data flow,
multi-tenancy, and scaling considerations.
