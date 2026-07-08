# API Reference (via api-gateway, port 8000)

## POST /api/v1/auth/login
Body: `{"username": "admin", "password": "admin123"}`
Returns: `{"access_token": "...", "token_type": "bearer", "expires_in": 3600}`

## POST /api/v1/documents/ingest
Multipart form: `file`, `tenant_id`
Headers: `Authorization: Bearer <token>`
Returns: `{"document_id": "...", "status": "queued"}`

## GET /api/v1/documents/{document_id}/status
Returns: `{"status": "queued|chunking|embedding|completed|failed", "chunks_created": N}`

## POST /api/v1/retrieve
Body: `{"query": "...", "top_k": 5, "filters": {}}`
Returns: `{"query": "...", "results": [{"chunk_id","document_id","text","score","metadata"}]}`

## POST /api/v1/query
Body: `{"query": "...", "top_k": 5, "conversation_id": null, "filters": {}}`
Returns: `{"answer": "...", "sources": [...], "conversation_id": null}`

## GET /health (every service)
## GET /api/v1/system/health (monitoring-service, aggregated)
## GET /metrics (Prometheus format, monitoring-service and select services)
