# How Nexus AI Engine works

**Audience:** product, operations, and integrators  
**See also:** [README](../../README.md) · [spec overview](../spec/000-ai-engine-overview.md) · [user guide](../user-guide/000-user-guide-index.md)

---

## What it is

**Nexus AI Engine** is the **compute plane** for Nexus: a shared service that runs
**versioned business journeys** as production workflows. Operators and engineers
define journeys as YAML/JSON graphs (stages, steps, dependencies). The engine
**compiles** those graphs, **schedules** work on a **worker fleet**, and runs each
step as a **registered tool** — with retries, approvals, audit logs, and live
progress.

**Nexus Ontology** remains the **data plane**: virtual entities (VDL), connectors,
schema, mappings, and credentials. The AI Engine **does not** replace the knowledge
graph; it **executes** what you designed once Ontology (or a copilot session) produced
a journey.

---

## The problem it solves

Enterprises want AI-assisted processes — order-to-cash, demand forecasting, inventory
risk, call-quality journeys, telco assurance flows — without treating every batch as
an open-ended chat session.

| Pain | What goes wrong | What the engine does |
|------|-----------------|----------------------|
| **Re-planning every run** | An LLM rebuilds a plan on each execution; cost and behavior drift | Journeys are **authored once**, stored, versioned, and **replayed** deterministically |
| **No operations-grade runs** | Hard to retry, schedule, cap concurrency, or prove what ran | **Executions** with FSM state, queue depth, DLQ, SSE, and S3/DynamoDB audit |
| **Compute tied to the UI API** | Heavy tool work blocks ontology or backend pods | **Independent scale-out** of workers and API from Ontology services |
| **Opaque hand-offs** | Copilot output does not become reviewable production code | **Journey DSL** + Journey Studio: human review before unattended runs |

The execution loop is intentionally **not** an LLM planner. Reasoning (copilot,
planner in Ontology) may **create or edit** a journey at design time. Runtime ticks
dispatch **tools + fixed params**; optional model calls stay **inside a single step**,
bounded by that step's inputs and retry policy.

---

## Who uses it

| Persona | Typical interaction |
|---------|---------------------|
| **Operations / domain owners** | Journey Studio — browse journeys, start runs, schedules, queue health, live logs |
| **Platform / SRE** | Kubernetes deploy, worker scale, diagnostics, runbooks |
| **Product engineers** | Publish **tool packages**, wire Ontology VDL/Connector APIs, embed library or HTTP API |
| **AI / copilot hosts** | Submit compiled journeys via REST, MCP, or SDK; monitor SSE |

---

## End-to-end flow

```text
Design (human, Studio, or copilot) → validate & version journey in store
    → submit execution (API, schedule, or MCP)
    → JourneyCompiler → ExecutionGraph (shared contract with nexus-sre)
    → ExecutionManager tick loop → ToolDispatcher → registered tools
    → tools call Ontology via nexus-tool-sdk (VDL / Connector HTTP)
    → artifacts in S3, state in DynamoDB, SSE to UI
```

### Journey shape (simplified)

A **journey** is a **directed workflow**:

1. **Stages** form a **DAG** — `depends_on` orders phases (e.g. entity resolution → three-way match → exceptions) with explicit parallelism where allowed.
2. **Steps** inside a stage compile to an **ExecutionGraph**: sequential links, **parallel** fan-out, and **`foreach`** over structured items.
3. Each step names one **tool** from the AI Engine registry with fixed `params` (often binding prior outputs, e.g. `$opportunities`).

```yaml
apiVersion: nexus.ai/v1
kind: Journey
metadata:
  id: order-to-cash-monitor
  version: 3
spec:
  stages:
    - id: entity_resolution
      depends_on: []
      steps:
        - id: fetch_opportunities
          tool: query_virtual_entity
          params: { entity: Opportunity, limit: 500 }
    - id: three_way_match
      depends_on: [entity_resolution]
      steps:
        - id: match_lines
          tool: o2c_match_order_delivery_invoice
          params: { tolerance_pct: 0.01 }
```

---

## Architecture (compute vs data)

```text
 Submitters (Studio · MCP · schedulers · SDK)
        │ REST / MCP — submit journey & execution
        ▼
┌──────────── Nexus AI Engine (compute) ────────────┐
│ FastAPI (+ SSE) → journey store → ExecutionManager │
│        → JourneyCompiler → ToolDispatcher → workers │
│ DynamoDB (journeys, runs) · S3 (logs, reports)     │
└──────────────────────┬────────────────────────────┘
                       │ HTTP (nexus-tool-sdk)
                       ▼
              ┌── Nexus Ontology (data) ──┐
              │ VDL · Connectors · schema │
              └───────────────────────────┘
```

---

## Demos and walkthrough media

Repository assets (GIF previews for README; full length in `docs/functional/`):

| Topic | Preview | Full video |
|-------|---------|------------|
| **Reasoning vs execution** — where copilot/ontology design ends and deterministic runs begin | `docs/assets/nexus-reasoning-preview.gif` | [nexus-reasoning.mp4](./nexus-reasoning.mp4) |
| **Nexus for telco** — operational journeys on network and assurance data | `docs/assets/nexus-telco-preview.gif` | [nexusai-for-telco.mp4](./nexusai-for-telco.mp4) |

---

## Reducing token and model cost

| Approach | Effect |
|----------|--------|
| DSL authored or revised at **design time** | Graph is stored and replayed; runtime does not re-plan with an LLM each run |
| **Deterministic tool steps** | Each step is `tool` + `params`; workers call Python tools and Ontology APIs |
| **Planner / copilot in Ontology** | Reasoning produces or edits a journey **once**; submitters hand a versioned definition to the engine |
| **Structured step outputs** | Downstream steps consume JSON fields (`$item.foo`), not long narrative context |
| **Versioned prompts catalog** | Templates for tools that *do* call models — not re-embedded on every orchestration tick |

---

## Further reading

- Specifications: [`docs/spec/README.md`](../spec/README.md)
- Journey DSL: [`docs/spec/010-journey-dsl.md`](../spec/010-journey-dsl.md)
- Execution engine: [`docs/spec/020-execution-engine.md`](../spec/020-execution-engine.md)
- Operator guide: [`docs/user-guide/`](../user-guide/)
- Delivery plan: [`docs/dev-plan/000-master-plan.md`](../dev-plan/000-master-plan.md)