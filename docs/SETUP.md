# Setup Guide

## Prerequisites
- Docker + Docker Compose
- A Pinecone account (https://www.pinecone.io) and API key
- An Anthropic and/or OpenAI API key

## Steps

1. `cp .env.example .env` and fill in:
   - `PINECONE_API_KEY`
   - `OPENAI_API_KEY` (embeddings, or set `EMBEDDING_PROVIDER=sentence-transformers` for a free local fallback)
   - `ANTHROPIC_API_KEY` (RAG answer generation) or set `LLM_PROVIDER=openai`
2. `docker compose up --build`
3. Verify all services are healthy: `curl http://localhost:8008/api/v1/system/health`
4. Login, ingest a document, and query — see the README Quick Start section.

## Production Deployment (Kubernetes)

1. Build & push images to your registry (or let the provided GitHub Actions
   workflow in `.github/workflows/ci-cd.yml` do it on push to `main`).
2. Provision infra with Terraform: `cd infrastructure/terraform && terraform init && terraform apply`
   (creates the EKS cluster, VPC, ECR repos, Secrets Manager entries, and the Pinecone index).
3. Create the real secret from the template:
   `cp infrastructure/kubernetes/02-secrets.yaml.example infrastructure/kubernetes/02-secrets.yaml`
   and fill in real values (or use `kubectl create secret generic ...` directly, or External Secrets Operator).
4. `kubectl apply -f infrastructure/kubernetes/`
5. Point DNS at the Ingress load balancer, verify `rag.yourcompany.com/health` (via api-gateway).
