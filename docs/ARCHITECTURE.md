# Architecture

## Data Flow

1. **Ingestion**: `ingestion-service` accepts file uploads, extracts raw text
   (PDF/DOCX/TXT/MD/HTML), and kicks off an async background pipeline.
2. **Chunking**: `chunking-service` recursively splits text on paragraph ->
   sentence -> word boundaries with configurable size/overlap, preserving
   semantic coherence better than naive fixed-size splitting.
3. **Embedding**: `embedding-service` batches chunk text through an embedding
   model (OpenAI `text-embedding-3-small` by default, with a local
   `sentence-transformers` fallback for offline/dev use) and upserts vectors
   into Pinecone with rich metadata (`document_id`, `tenant_id`, `chunk_index`,
   truncated `text` for citation display).
4. **Retrieval**: `retrieval-service` embeds the incoming query the same way,
   then performs a cosine-similarity `top_k` search in Pinecone, scoped to the
   caller's `tenant_id` via both **namespace** and **metadata filter** (defense
   in depth for multi-tenant isolation).
5. **Generation**: `llm-service` builds a grounded prompt from retrieved
   chunks and calls Anthropic Claude (or OpenAI as an alternate provider),
   instructing the model to answer only from context and cite `[doc_id]`.
6. **Gateway**: `api-gateway` is the only externally-exposed service. It
   verifies JWTs against `auth-service` and proxies to internal services,
   which are otherwise unreachable from outside the cluster network.
7. **Monitoring**: `monitoring-service` polls `/health` on every service and
   exposes Prometheus-format `/metrics`; Prometheus + Grafana configs are
   provided under `monitoring/`.

## Multi-Tenancy

- Every request carries a `tenant_id` (derived from the JWT claims at the
  gateway, not trusted from the client body).
- Pinecone vectors live in a **namespace per tenant**, and every query also
  applies a `tenant_id` metadata filter, so a bug in one layer doesn't leak
  data across tenants.

## Scaling Considerations

- `embedding-service` and `llm-service` are the most compute/IO heavy;
  the Kubernetes HPA example scales `embedding-service` on CPU utilization.
- Ingestion pipeline steps run as background tasks; for higher throughput,
  swap the in-process `BackgroundTasks` for a real queue (SQS/RabbitMQ/Celery)
  and make `ingestion-service` publish a job rather than call downstream
  services synchronously.
- The in-memory document status tracker in `ingestion-service` should be
  replaced with Redis or Postgres for a multi-replica deployment.

## Security Notes

- `auth-service` ships with a demo in-memory user store — replace with your
  real IdP (Okta/Azure AD/Cognito) or a proper user database before production use.
- Secrets (Pinecone/OpenAI/Anthropic API keys, JWT secret) are injected via
  environment variables / Kubernetes Secrets — never commit real values;
  `.env.example` and `02-secrets.yaml.example` are templates only.
- All inter-service calls happen over the internal cluster network; only
  `api-gateway` should be exposed via the Ingress.
