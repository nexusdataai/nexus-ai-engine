# Nexus AI Engine — Telco Revup integration

Revenue UI and workers call **AI Engine** for journey CRUD, job execution, schedules, and SSE. Telco Revup keeps calls, classification, WXCC, diagnostics, and reprocess APIs.

## Deploy checklist

1. **Data plane** — point engine config at existing tables (or migrate names):
   - `telco-revup-{env}-transformation-system` (DynamoDB)
   - Journey logs/reports S3 buckets
2. **Redis** — job queue for workers (`REDIS_URL`)
3. **Workers** — enable `JOB_WORKER_ENABLED=true` on AI Engine worker Deployment
4. **Stages** — register telco stage ids (`call_process`, `job_archival`, `qa_dashboard_precompute`, …)

## Worker env

```bash
REGISTER_DEMO_STAGES=false
REGISTER_TELCO_REVUP_STAGES=true
TELCO_REVUP_BACKEND_ROOT=/path/to/nexus-telco-revup/backend
REVUP_DOMAIN_BASE_URL=http://telco-revup-local-backend:8000
```

`REGISTER_TELCO_REVUP_STAGES` imports stage classes from the Revup backend tree when `TELCO_REVUP_BACKEND_ROOT` is set (colocated worker image or dev mount).

## UI

Frontend `public/config.json`:

```json
{
  "api": { "baseUrl": "" },
  "aiEngine": { "baseUrl": "https://ai-engine.example" }
}
```

Revup advertises cutover hints at `GET /api/v1/config/platform`.

## Ingress

See [telco-revup ingress doc](../../../nexus-telco-revup/docs/backend-refactor/ingress-ai-engine.md).

## Route parity

Compare paths with [ROUTE_PARITY.md](../spec/ROUTE_PARITY.md) when wiring `callProcessingJourneyService`.