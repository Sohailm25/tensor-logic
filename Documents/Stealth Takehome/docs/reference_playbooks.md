ABOUTME: Reference-only playbooks for proposed multi-cloud RAG implementation steps.
ABOUTME: Provides IaC, service scaffold, data/retrieval, and scheduling/router guides without executing code.

# Reference Playbooks (Proposal-Only)

## Diagrams (for quick orientation)
```mermaid
flowchart LR
 Dev[Dev pushes to git] --> Repo[Repo (IaC + Helm + services)]
 Repo -->|Argo CD sync| Cluster[Kubernetes Cell]
 Cluster --> GPUOp[NVIDIA GPU Operator]
 Cluster --> HelmApps[Platform Helm Charts]
 HelmApps --> GW[API Gateway]
 HelmApps --> Router[Request Router]
 HelmApps --> Serving[LLM Serving Pool]
 HelmApps --> Retrieval[Retrieval + Vector DB]
 HelmApps --> Obs[Observability Stack]
 Obs --> Control[Control Plane Dashboards]
```

```mermaid
sequenceDiagram
  participant Client
  participant Gateway
  participant Router
  participant Retrieval
  participant VectorDB
  participant Model
  Client->>Gateway: POST /v1/rag/chat/completions (stream)
  Gateway->>Router: RouteRequest (context_len, tools, policy)
  Router->>Retrieval: fetch context (tenant ACL)
  Retrieval->>VectorDB: dense+BM25 search
  VectorDB-->>Retrieval: top-K docs
  Retrieval-->>Router: reranked context
  Router->>Model: stream prompt with citations
  Model-->>Gateway: streamed tokens
  Gateway-->>Client: SSE/WebSocket stream
```

```mermaid
flowchart TD
  subgraph RoutingScorer
    Metrics[Latency/queue/cost/util/health]
    Policy[Region/tier/cost caps/residency]
    Score[Score backends + hedge?]
  end
  RouterInput[Request + policy + metrics] --> Metrics
  RouterInput --> Policy
  Metrics --> Score
  Policy --> Score
  Score --> Decision[Chosen backend(s)]
  Decision --> GWReturn[Gateway streams via chosen backend]
```

```mermaid
flowchart LR
  Source[Docs/Data sources] --> Parse[Parsing/Extraction]
  Parse --> Chunk[Chunking (semantic/recursive/sentence)]
  Chunk --> Embed[Embeddings (BGE-M3 etc.)]
  Embed --> StoreText[Object Store + Metadata]
  Embed --> Vectors[Vector DB (pgvector/Qdrant/Milvus)]
  Vectors --> Eval[Offline eval (MRR/nDCG, faithfulness)]
```

## 1) IaC + GitOps Baseline (Terraform/Helm/Argo) — blueprint
- **Objective**: Document how to stand up a repeatable cell (no apply here). Use as runbook when green-lit.
- **Terraform modules to define** (inputs/outputs only):
  - `infra/terraform/modules/eks-cell` (or gke/aks variants): VPC, subnets, NAT, control-plane, GPU node groups, IAM roles, security groups; outputs: kubeconfig, cluster name, node labels.
  - `modules/coreweave-cell`: credentials secret, GPU node pools with class labels, storage classes.
  - `modules/onprem-cell`: kubeadm/RKE2 bootstrap vars, MetalLB config, storage class for local NVMe, out-of-band IPMI creds placeholder.
- **Composition**: environment folders `infra/terraform/envs/{prod-us-east-1, prod-coreweave-ord, onprem-nyc, onprem-sf}` with backend configs + minimal tfvars (cidrs, instance_types, gpu_labels).
- **Helm/Argo layout**:
  - `infra/helm/platform/charts/{api-gateway,request-router,model-serving,retrieval,embeddings,observability}` with values overlays per provider (GPU types, tolerations, node selectors, storage class, ingress).
  - `infra/helm/argo-apps/` Application CRs pointing to each chart + values; bootstrap script `scripts/bootstrap_cluster.sh` applies Argo CD then Argo Applications.
- **Provider onboarding checklist (reference)**:
  1. Validate GPU image/driver matrix (CUDA, kernel) for target nodes.
  2. Install NVIDIA GPU Operator (Helm) with DCGM exporter enabled.
  3. Apply Argo CD install manifest; sync ApplicationSet for platform charts.
  4. Run smoke test: deploy Tier S model with synthetic load; confirm metrics scrape and logs.
- **Gaps/assumptions to flag**: precise CIDR/IP allocations, TLS cert source (ACM/Let’s Encrypt/on-prem CA), object-store choice per site (S3/GCS/MinIO), and Git repo URLs for Argo sources.

## 2) Service Scaffold Reference (Go API Gateway, Python Inference/Router)
- **Goal**: Define structure and key packages; no code generation yet.
- **Gateway (Go + chi/fiber)**:
  - Packages: `router` (routes), `middleware/{auth,ratelimit,tracing}`, `proxy/loadbalancer`.
  - Endpoints: `/v1/rag/chat/completions`, `/v1/chat/completions`, `/v1/embeddings`, admin `/v1/admin/{models,corpora,clusters,policies}`; health `/health`, `/health/ready`, `/metrics`.
  - Streaming via WebSocket or SSE; keep connection pools warm to backends; include circuit-breaker middleware hook.
  - Config file template: YAML with backend pools, policy defaults, budget caps, hedging toggle.
- **Inference service (Python, FastAPI + vLLM/TensorRT wrappers)**:
  - Modules: `api/routes.py`, `engine/{vllm_wrapper.py,trtllm_wrapper.py}`, `routing/intelligent_router.py`, `routing/circuit_breaker.py`, `config/model_configs.yaml`.
  - Supports OpenAI-compatible interface; emits OTEL spans; exposes Prometheus metrics (`/metrics`).
  - Reference dependency set: `fastapi`, `uvicorn[standard]`, `vllm`, `nvidia-tensorrt-llm` (where licensed), `prometheus_client`, `opentelemetry-sdk`, `pydantic`.
- **Shared proto/contract**: Define `CompletionRequest`/`CompletionResponse` schema once in `libs/rag` for Go/Python parity; consider buf or simple JSON schema.
- **Gaps**: Auth provider integration (OIDC issuer), exact rate limits per tenant, and whether to bundle WebSocket fan-out (NATS/Kafka) — defer to later decision.

## 3) Data & Retrieval Decision Guide (Vector DB, ingestion, rerank)
- **Starting point**: If corpus <1M chunks → Postgres + pgvector; 1M–100M → Qdrant; >100M or strict HA → Milvus/Zilliz; managed/SOC2-fast → Pinecone.
- **Schema reference (pgvector)**: `chunks(doc_id, tenant_id, embedding vector(1024), content text, acl_tags jsonb); HNSW index with cosine ops; partition by tenant if large.`
- **Ingestion blueprint**:
  - Connectors: S3/GCS/Azure, HTTP, Git, DB (read-only).
  - Parsing: LlamaParse/Unstructured; retry policy; MIME whitelist.
  - Chunking strategies table: semantic, recursive 512/50 overlap, sentence-based, markdown headers; choose based on doc type.
  - Embeddings: default BGE-M3 self-host; alt text-embedding-3-large API; store raw text in object store + metadata/ACL tags in DB.
- **Retrieval**:
  - Auth filter first (ABAC on `acl_tags`).
  - Hybrid: dense top-100 + BM25; rerank top-10 with Cohere v3 (API) or BGE-Reranker-v2-m3 (self-host).
  - Context assembly: de-dup, diversity by doc/source, enforce token budget.
- **Quality gates**: nightly eval set per corpus; measure MRR/nDCG, answer faithfulness (Ragas/HalDetect), latency per stage; block index/model changes on regression.

## 4) Scheduling & Router Dry-Run Plan (No GPUs required)
- **Batch (ingestion/indexing)**:
  - Define Kueue `ClusterQueue` flavors by GPU type (h100, a100, l40s, 4090) and `LocalQueue` per tenant/team with quotas.
  - Simulate with CPU-only jobs to validate admission/queuing behavior (kubectl jobs + kueue dry-run if available).
- **Online routing**:
  - Metric inputs: synthetic Prometheus metrics for `p99_ftl`, `queue_depth`, `gpu_util`, `error_rate`, `cost_per_token`.
  - Dry-run harness: feed CSV of backend metrics into router scoring function; assert backend choice changes with cost/latency perturbations; include hedging toggle.
  - Circuit breaker: table-top test scenarios (3 failures, P99 breach) and expected state transitions (closed→open→half-open).
- **UI/Config stubs**:
  - Routing Policy Editor config file template (YAML): allowed tiers, max cost/1k tokens, allowed regions/providers, hedging on/off, residency required (bool), budget per tenant/day.
  - Capacity dashboard data model: GPU inventory grouped by flavor, utilization, maintenance windows, health score.
- **Risks to monitor**: accuracy of synthetic metrics vs real engines; need for topology-aware scoring (NVLink vs PCIe) — plan to add once GPU telemetry available.

## 5) Alignment with Sohail’s experience (where to lean in)
- Wendy’s: sub-500ms P99 via persistent connections, hedging, circuit breakers; apply to gateway/router defaults.
- JPMorgan: PII redaction + multi-tenant streaming/backpressure; bake redaction into retrieval/generation path and enforce WebSocket backpressure handling.
- Jack Henry: Go operators and Kubernetes CRDs; leverage for Fleet Manager/cluster registration controllers if needed.

## 6) Alternatives & Tradeoffs (quick reference)
- **Inference**: vLLM (flexible, strong batching) vs TensorRT-LLM (max throughput, build complexity) vs SGLang (structured JSON) vs TGI (fast proto). Choose by model stability and ops cost.
- **Vector DB**: pgvector (<1M, SQL ease), Qdrant (<100M, good filters), Milvus/Zilliz (100M+, HA), Pinecone (managed/SOC2 fast start), Weaviate (multimodal/GraphQL).
- **Orchestration**: Dagster (asset-centric), Airflow (mature scheduling), Kubeflow (heavy but k8s-native ML), Prefect (lightweight, Pythonic).
- **Scheduler**: Kueue (k8s-native quotas), Volcano (gang scheduling), Run:ai (commercial, fractions), Slurm (HPC batch; on-prem large clusters).
- **Embeddings**: BGE-M3 (self-host, multilingual), text-embedding-3-large (API, quality), E5-mistral-7b-instruct (long context), nomic-embed-text (fast, open).
- **Rerankers**: Cohere v3 (highest accuracy API), BGE-Reranker-v2-m3 (self-host), Jina Reranker (balance), ColBERTv2 (if passage-level late interaction desired).
- **Gateways**: Go custom (low latency), Envoy/Contour/Nginx with Lua filters (if preferring off-the-shelf), FastAPI-only (simpler but higher latency).
- **Storage**: Object store (S3/GCS/MinIO) default; consider WekaFS/GPFS/Lustre for rack-scale shared FS—needs storage SME.

## 7) Open Items / Requests for Later Clarification
- TLS/cert management choice per environment (ACM vs Cert-Manager vs on-prem CA).
- Preferred managed secret store (AWS Secrets Manager, GCP Secret Manager, HashiCorp Vault, on-prem KMS/HSM).
- Data residency policies per tenant; which regions are hard constraints vs soft preferences.
- Compliance scope (SOC2 only vs HIPAA/PCI) to finalize logging/retention posture.

## 8) Enhancement ideas to make this truly all-in-one (future doc work)
- Add provider-specific tfvars examples (AWS/CoreWeave/RunPod/on-prem) with minimal sane defaults and cost notes.
- Include latency/cost budgeting worksheets (spreadsheets or Markdown tables) per tier and provider.
- Add “Monday playbook” checklists per role (SRE, ML Eng, App Dev) with 30/60/90-day maturity ladders.
- Provide sample OTEL spans/metric names and Grafana dashboard JSON stubs.
- Offer security/compliance appendix with log retention matrix and data-flow diagrams annotated for PII.
- Supply FAQ with decision trees: “When to choose tier?”, “When to rerank?”, “When to hedge requests?”.
