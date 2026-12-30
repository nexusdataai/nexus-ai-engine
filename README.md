<div align="center">

# Nexus AI Engine

<video controls width="100%" poster="https://img.youtube.com/vi/nUMGAyMK6dg/maxresdefault.jpg">
  <source src="https://github.com/nexusdataai/nexus-ai-engine/raw/main/docs/functional/nexus-ai-engine.mp4" type="video/mp4">
</video>
<p><sub>Also on <a href="https://youtu.be/nUMGAyMK6dg">YouTube</a> · GitHub README cannot embed YouTube players (iframes are blocked); this player streams the same demo from the repository.</sub></p>

### Run versioned business journeys at scale — without re-planning every batch with an LLM

Define **journeys** as declarative graphs; the engine **compiles** them, **schedules** work on a **worker fleet**, and runs each step as a **registered tool** — retries, approvals, audit logs, and live progress — while **Nexus Ontology** stays the **data plane** (VDL, connectors, schema, credentials).

<p>
  <a href="VERSION"><img src="https://img.shields.io/badge/Release-0.3.1-2563eb?style=for-the-badge&labelColor=1e293b" alt="Release 0.3.1"></a>
  <a href="#how-it-works"><img src="https://img.shields.io/badge/Journeys-DSL_%C2%B7_DAG_%C2%B7_tools-0ea5e9?style=for-the-badge&labelColor=1e293b" alt="Journeys: DSL, DAG, tools"></a>
  <a href="docs/spec/000-ai-engine-overview.md"><img src="https://img.shields.io/badge/Plane-Compute-7c3aed?style=for-the-badge&labelColor=1e293b" alt="Compute plane"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-475569?style=for-the-badge&labelColor=1e293b" alt="License: MIT"></a>
</p>

[Problem](#the-problem) · [Platform](#nexus-platform) · [Highlights](#highlights) · [Demos](#demos) · [How it works](#how-it-works) · [Quick start](#quick-start) · [Studio](#journey-studio) · [Develop](#development) · [Specs](#specifications) · [Integrate](#integration-guidelines)

</div>

---

Operations teams want AI-assisted processes — **order-to-cash**, **demand forecasting**, **inventory risk**, **call-quality**, **telco assurance** — without letting every user prompt re-run a full LLM “planner” on every batch. Nexus AI Engine turns those processes into **versioned, reviewable journeys** that run like production software: predictable cost, observable runs, and a clean hand-off from copilot-assisted **design** to unattended **execution**.

Functional deep dive: [`docs/functional/howitworks.md`](docs/functional/howitworks.md) · authoritative specs: [`docs/spec/README.md`](docs/spec/README.md) · operators: [`docs/user-guide/`](docs/user-guide/) · delivery: [`docs/dev-plan/000-master-plan.md`](docs/dev-plan/000-master-plan.md).

## The problem

| Today | With Nexus AI Engine |
|-------|----------------------|
| LLM re-plans on every run → cost drift and surprises | Journey **authored once**, stored, versioned, **replayed** deterministically |
| Heavy tool work inside a single API pod | **Workers scale** on queue depth; API stays thin |
| Copilot output is hard to operationalize | **Journey DSL** + Studio: review before production schedules |
| Credentials mixed with compute | **Ontology** holds secrets; tools call **VDL / Connector** over HTTP |

The engine was **extracted from `nexus-backend`** so execution scales independently from ontology UI and control-plane APIs, while keeping the **same executor semantics as nexus-sre** (FSM, graph scheduling, retries, verification) for **business DSL journeys**, not only infra remediation.

## Nexus platform

| Plane | Repository / service | Role |
|-------|----------------------|------|
| **Data** | Nexus Ontology | Knowledge graph, VDL queries, connectors, schema, credentials — **no production journey execution** |
| **Compute** | **Nexus AI Engine** (this repo) | Compiles and runs journeys; **tool registry**; DynamoDB + S3 state |
| **Design-time AI** | Ontology copilot / planner | Produces or edits journeys **once**; submitters pass a versioned definition to the engine |
| **Infra automation** | nexus-sre | Complementary executor for **LLM-produced** remediation plans |

## Highlights

| Capability | Details |
|---|---|
| **Journey DSL** | Stages (DAG), steps, `parallel` / `foreach`; compiles to **ExecutionGraph** shared with nexus-sre |
| **Deterministic runtime** | No LLM inside the orchestration tick loop; optional models only inside individual tools |
| **Tool registry** | Published Python packages; **nexus-tool-sdk** → Ontology VDL & Connector APIs |
| **Operations surface** | FastAPI, SSE live streams, MCP, queue snapshots, schedules, diagnostics |
| **Journey Studio** | React UI — browse, edit YAML, validate, run, monitor executions with a live graph |
| **Distributed runtime** | Redis Streams job workers, Temporal durable ticks (production path), concurrency caps |
| **Deployable stack** | K3s local dev, kube-operator rollouts, reference Docker images |
| **Embeddable** | Python library, mounted FastAPI routers, or standalone microservice |

## Demos

Walkthrough at the top of this page: **Nexus Hybrid AI Engine** — deterministic journey steps, frontier models only where needed, and **AI Automation** for operators.

| Where | Link |
|-------|------|
| **Play on GitHub** | Use the **video player** under the title ( [`docs/functional/nexus-ai-engine.mp4`](docs/functional/nexus-ai-engine.mp4) ) |
| **YouTube** | [youtu.be/nUMGAyMK6dg](https://youtu.be/nUMGAyMK6dg) |

## How it works

```
Author (YAML/JSON or Studio) → validate + version in store
    → submit execution (API / schedule / MCP)
    → JourneyCompiler → ExecutionGraph
    → ExecutionManager → ToolDispatcher → tool packages → Ontology APIs
    → logs & reports (S3) + SSE to UI
```

<picture>
  <img alt="Journey Studio journeys grid" src="docs/user-guide/images/v0.2.0-alpha/alpha-U1-journeys-grid.png" width="49%" />
  <img alt="Order-to-cash journey detail with stages" src="docs/user-guide/images/v0.2.0-alpha/alpha-U2-o2c-detail.png" width="49%" />
</picture>

<picture>
  <img alt="Start processing a journey run" src="docs/user-guide/images/v0.2.0-alpha/alpha-U3-start-processing.png" width="49%" />
  <img alt="Live logs drawer during execution" src="docs/user-guide/images/v0.2.0-alpha/alpha-U5-logs-drawer.png" width="49%" />
</picture>

<details>
<summary>Architecture diagram (Mermaid)</summary>

```mermaid
flowchart TB
  subgraph submitters [Submitters]
    journeyUi[Journey Studio UI]
    mcpClients[MCP clients]
    schedulers[Schedulers]
    sdkClients[SDK and microservices]
  end

  subgraph ontologyPlane [Nexus Ontology data plane]
    vdlApi[VDL query API]
    connectorApi[Connector invoke API]
    schemaLayer[Schema mappings credentials]
  end

  subgraph computePlane [Nexus AI Engine compute plane]
    fastApi[FastAPI API SSE MCP]
    dslStore[Journey DSL store]
    compiler[JourneyCompiler]
    execMgr[ExecutionManager FSM]
    toolDispatch[ToolDispatcher]
    workerPool[Workers Redis Temporal pool]
    toolRegistry[Tool registry packages]
  end

  subgraph persistence [Persistence]
    dynamoDb[("DynamoDB journeys executions")]
    s3Bucket[("S3 logs reports")]
  end

  sdkClients -->|POST executions| fastApi
  mcpClients --> fastApi
  schedulers --> fastApi
  journeyUi --> fastApi
  fastApi --> dslStore
  fastApi --> execMgr
  execMgr --> compiler
  execMgr --> toolDispatch
  toolDispatch --> toolRegistry
  toolRegistry --> workerPool
  workerPool -->|HTTP| vdlApi
  workerPool -->|HTTP| connectorApi
  execMgr --> dynamoDb
  workerPool --> s3Bucket
  fastApi -->|SSE| journeyUi
  schemaLayer -.-> vdlApi
  schemaLayer -.-> connectorApi
```

</details>

Deeper architecture: [`docs/spec/001-system-architecture.md`](docs/spec/001-system-architecture.md) · DSL: [`docs/spec/010-journey-dsl.md`](docs/spec/010-journey-dsl.md) · executor: [`docs/spec/020-execution-engine.md`](docs/spec/020-execution-engine.md).

### Token and model cost

| Approach | Effect |
|----------|--------|
| DSL authored at **design time** (human, Studio, copilot) | Graph stored and replayed; runtime does not re-plan each run |
| **Tool** steps with fixed `params` | Workers call tools and Ontology APIs, not open-ended chat |
| **Structured outputs** | Downstream steps bind JSON (`$item.foo`), not narrative history |
| **Prompts catalog** | Versioned templates for tools that call models — not on every tick |

## Quick start

**Local (in-memory, no AWS):**

```bash
make install-venv
source .venv/bin/activate
make serve                    # http://localhost:8000/health (or 8001 — see Makefile)
open http://localhost:8001/ui   # embedded Journey Studio + demo journeys
```

**Verify:**

```bash
curl -sf http://127.0.0.1:8000/health
curl -sf http://127.0.0.1:8000/api/v1/journeys/ | head -c 200
```

**Install as a package:**

```bash
pip install "nexus-ai-engine[server,aws]"
# editable monorepo dev:
pip install -e /path/to/nexus-ai-engine
```

Extras: `[aws]` boto adapters · `[server]` FastAPI/uvicorn/MCP · `[harness]` test toolchain · `[test,dev]` full CI set.

## Journey Studio

Standalone React app (`frontend/`) and embedded UI in the Python package (`/ui`).

| Environment | URL |
|-------------|-----|
| Local Vite | `http://127.0.0.1:5173` (proxies API to `:8000`) |
| Embedded (reference server) | `http://localhost:8001/ui` |
| Cluster UI pod | `nexus-ai-engine-ui` service, port **8080** |

Bundled demo journeys include order-to-cash, call processing, demand forecasting, inventory optimization, and supply-chain risk. Guide: [`docs/user-guide/07-journey-studio.md`](docs/user-guide/07-journey-studio.md) · spec: [`docs/spec/UI.md`](docs/spec/UI.md).

## Current state

| Area | Status |
|------|--------|
| Journey DSL, validator, **compiler → ExecutionGraph** | Shipped |
| **ExecutionManager**, FSM, tool dispatch, verification hooks | Shipped |
| Reference **FastAPI** (journeys, jobs, queue, executions, prompts, diagnostics) | Shipped |
| **Journey Studio** frontend | Shipped (evolving toward v0.3.0 GA scope) |
| DynamoDB / S3 adapters, local K3s workflow | Shipped |
| **Redis Streams** `job_worker` | Shipped |
| **Temporal** workers | Present; production hardening per [v0.2.0 distributed runtime](docs/dev-plan/releases/v0.2.0-distributed-runtime.md) |
| **v1.0.0** production GA | Planned — [master plan](docs/dev-plan/000-master-plan.md) |

Semver is past initial `0.1.0a1` extraction; pin image tags and Python versions in production until **v1.0.0**. HTTP surface: [`docs/spec/ROUTE_PARITY.md`](docs/spec/ROUTE_PARITY.md).

## What ships in this repo

| Path | Contents |
|------|----------|
| `backend/` | `nexus_ai_engine` library + reference FastAPI/MCP server |
| `frontend/` | Journey Studio (Vite + React) |
| `deploy/k8s/` | Kubernetes manifests |
| `docs/` | Specs, user guide, functional demos ([`docs/functional/`](docs/functional/)) |
| `sdk/` | Tool SDK packages + sample journeys |
| `tests/` | Unit, integration, e2e, BDD |
| `Makefile` | Dev, test, K3s, deploy shortcuts |

Core Python modules: `config` · `factory` · `contracts` · `journeys` · `executor` · `adapters` · `server` · `testing`.

<details>
<summary>K3s-backed local dev (recommended for AWS-shaped persistence)</summary>

Backend and frontend on the host with hot reload, wired to the local K3s stack (Scylla/MiniStack/MinIO).

**Prerequisites** — from `nexus-deployer`: context `local`, operator deploy, local AWS stack verified.

```bash
cd ../nexus-deployer/aws-login && ./set-context.sh 6
# register ai-engine-local namespace (operator or manifest)
cd ../../nexus-ai-engine
make init-k3s-local-aws
cp backend/.env.local.k3s.example backend/.env.local    # once
cp frontend/.env.local.k3s.example frontend/.env.local  # once
```

**Daily workflow:**

```bash
make ensure-k3s-dev    # port-forwards
make dev-backend       # :8000
make dev-frontend      # :8080
make verify-k3s-dev
```

| Service | Endpoint |
|---------|----------|
| Backend API | http://localhost:8000 |
| Frontend UI | http://localhost:8080 |
| DynamoDB (Scylla) | http://127.0.0.1:8001 |

Do **not** reuse prod `backend/.env.local` for K3s — use `.env.local.k3s.example` (`CAPABILITY_NAME=ai-engine`, `ENVIRONMENT=local`). Demo journeys seed on first local API start (`SEED_DEMO_JOURNEYS`, default on) or via `make seed-k3s-dev-journeys`.

</details>

<details>
<summary>Deploy (kube-operator)</summary>

```bash
cd ../nexus-deployer/kube-operator
./bump-version.sh ai-engine-all patch --ai-engine-dir ../../nexus-ai-engine
./package-images.sh --only-ai-engine-images --ai-engine-dir ../../nexus-ai-engine
./create-ecr-images.sh --only-ai-engine-images
./app-rollout.sh --capability ai-engine --env dev --version <tag> ai-engine-all
```

Or from this repo: `make deploy-dev`. Images: `nexus-ai-engine-api`, `nexus-ai-engine-ui`. Namespace: `ai-engine-{env}`.

Legacy EKS: [`scripts/legacy-deploy/README.md`](scripts/legacy-deploy/README.md).

</details>

## Integration guidelines

| Mode | Best for |
|------|----------|
| **1. Python library** | Direct service calls in your app — `build_engine(EngineConfig(...))` |
| **2. Mount FastAPI routers** | Existing FastAPI host; you own auth middleware |
| **3. Standalone pod** | HTTP boundary, polyglot clients |
| **4. MCP** | `nexus-ai-engine serve --mcp-stdio` or `--mcp-http` |
| **5. Test harness** | `nexus_ai_engine.testing` fixtures — in-process or against a deployed URL |

Configuration flows through **`EngineConfig`** only (library does not read env); the reference server CLI maps env vars for convenience. Auth, multi-tenant key layout, and cross-pod SSE require host-app or ingress choices — see prior integration detail in git history or expand via [`docs/spec/`](docs/spec/).

**Health probes:** `/health` (liveness) · `/readiness` · `/version`.

## Development

```bash
make install-venv && source .venv/bin/activate
make test                # fast unit tier
make test-all            # full CI tiers
make lint && make typecheck
make all                 # pre-push gate
```

Test layout: [`tests/README.md`](tests/README.md).

## Specifications

| Doc | Topic |
|-----|--------|
| [000 Overview](docs/spec/000-ai-engine-overview.md) | Vision, mission, concepts |
| [010 Journey DSL](docs/spec/010-journey-dsl.md) | Journey language |
| [020 Execution engine](docs/spec/020-execution-engine.md) | FSM, ticks, dispatch |
| [030 Worker runtime](docs/spec/030-distributed-worker-runtime.md) | Queue, workers, Temporal |
| [040 Tool registry](docs/spec/040-tool-registry-integration.md) | Published tools |
| [041 Ontology data plane](docs/spec/041-ontology-data-plane-api.md) | VDL / Connector contract |

## License

MIT — see [LICENSE](LICENSE).