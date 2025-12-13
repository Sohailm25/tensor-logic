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

## 9) Provider tfvars / values overlays (reference only)
- **AWS (EKS, H100)** — indicative on-demand 8×H100 hourly is region-dependent; refresh via AWS calculator before launch.
```hcl
# infra/terraform/envs/prod-us-east-1/terraform.tfvars
cluster_name       = "rag-prod-use1"
region             = "us-east-1"
instance_type      = "p5.48xlarge" # 8×H100
node_desired       = 2
node_min           = 1
node_max           = 4
gpu_node_labels    = { "gpu.nvidia.com/class" = "H100", "tier" = "tier3-4" }
```
```yaml
# infra/helm/platform/values/aws-use1.yaml (excerpt)
nodeSelector:
  gpu.nvidia.com/class: H100
tolerations:
  - key: "nvidia.com/gpu"
    operator: "Exists"
storageClass: gp3
ingress:
  className: alb
```
- **GCP (GKE a3-highgpu-8g, ~USD 88.49/hr on-demand as of 2025-12)** citeturn0search2
```hcl
cluster_name    = "rag-gcp-uc1"
zone            = "us-central1-a"
machine_type    = "a3-highgpu-8g"
node_count      = 2
gpu_labels      = { "gpu.nvidia.com/class" = "H100", "tier" = "tier3-4" }
```
- **CoreWeave (H100 NVL, on-demand example ~USD 49.24/hr for 8×H100 pod) as of 2025-12** citeturn0search1turn0search3
```yaml
# values-coreweave.yaml
nodeSelector:
  gpu.nvidia.com/class: H100_NVLINK
resources:
  limits:
    nvidia.com/gpu: 2   # TP=2 for 70B
storageClass: triton-default
```
- **RunPod (H100 dedicated pods ~USD 2.59–2.99/hr per GPU as of 2025-12)** citeturn0search6
```yaml
# runpod-endpoint-config.yaml (conceptual)
gpu: H100
image: ghcr.io/org/vllm-openai:latest
env:
  MODEL_NAME: meta-llama/Llama-3.1-8B-Instruct
replicas: 2
autoscale: disabled
network: dedicated
```
- **On-prem (rack cell)**: capture IPMI creds, VLANs, IB fabric IDs; point MetalLB address pool; storageClass `local-nvme`; mirror GPU Operator values with pinned driver version.

## 10) Latency & cost budgeting worksheets (reference)
- **Targets (P99 FTL)**: Tier S 100–500ms; Tier M 300–500ms; Tier L ≤1s; Tier XL ≤2s (admission-controlled).
- **Example cost per 1K tokens (indicative; refresh monthly)**:
| Tier | GPU/provider | Throughput (tok/s per GPU, assumed) | $/GPU-hr | Cost per 1K toks |
| --- | --- | --- | --- | --- |
| S | RTX 4090 RunPod | 500 | 0.44 | ~0.0009 |
| M | A100-40 RunPod | 200 | 1.89 | ~0.0095 |
| L | 2×H100 CoreWeave | 80 | 12.31 (≈2×6.155) | ~0.154 |
| XL | 8×H100 CoreWeave | 20 | 49.24 | ~2.46 |
- **Per-request envelope**: `cost_per_req ≈ (tokens_in+tokens_out)/throughput * $/GPU-hr / 3600`. Keep 20% headroom for variance.
- **Tracking**: add a budgeting sheet (future) keyed by tier/provider/region with sliders for batch size and context length; enforce budgets in policy engine.

## 11) Monday playbooks (role-based, reference)
- **SRE (weekly)**: check GPU fleet health/XID; rotate one node pool with canary; review P99 & queue alerts; run smoke test on Tier S; validate backups/replication status.
- **ML Engineer**: review offline eval deltas; reranker quality vs latency; update corpus manifests; propose model placements for forecasted demand; sanity-check prompt budgets.
- **App Developer**: verify SDK compatibility with latest API; run contract tests; review cost/budget reports; trial tier-downgrade for low-priority routes.

## 12) OTEL/Grafana stubs
- **Span names**: `gw.request`, `router.select_backend`, `retrieval.dense`, `retrieval.rerank`, `llm.generate`, `stream.send_chunk`.
- **Key attributes**: `tenant_id`, `model_id`, `backend_cluster`, `tier`, `context_tokens`, `tokens_in`, `tokens_out`, `route_decision`, `hedged`.
- **Prom metrics** (add to scrape configs): `vllm_num_requests_running`, `vllm_num_requests_waiting`, `vllm_time_to_first_token_seconds`, `dcgm_gpu_utilization`, `dcgm_fb_used_bytes`, `router_backend_score`, `router_decision_time_ms`.
- **Grafana panels to template**: P99 FTL by tier, queue depth by backend, GPU mem/util per flavor, cost per 1K tokens (from usage exporter), error rate by policy.

## 13) Security & compliance appendix (PII-aware flow)
```mermaid
flowchart LR
  Client --> GW
  GW --> Guard[PII Detector/Redactor]
  Guard --> Retrieval
  Retrieval --> Model
  Model --> PostCheck[Policy Check]
  PostCheck --> GW --> Client
  Audit[Audit Log] --- GW
  Audit --- Retrieval
  Audit --- Model
```
- **Data handling**: redact before LLM; tag chunks with ACL; encrypt in transit (mTLS intra-cluster) and at rest; immutable audit logs for admin actions.
- **Retention (proposed defaults)**: API logs 30d, traces 7d hot/30d cold, metrics 15d, audit logs 1y (align with SOC2; tighten for HIPAA/PCI).
- **Egress controls**: per-tenant flag to allow/deny external APIs; block PII-bearing prompts from leaving cell when disabled.

## 14) FAQ / Decision trees (quick cues)
- **Which tier?** If ctx <4K & simple Q&A → Tier S; general RAG/code → Tier M; complex reasoning/long ctx → Tier L; premium safety/accuracy → Tier XL with admission.
- **When to rerank?** Default yes for Tier S/M (largest quality lift); optional for L/XL if latency budget tight and retrieval already narrow.
- **Hedge or not?** Hedge critical paths when P99 SLO tight and cost budget allows; disable for bulk/low-priority traffic.
- **Vector DB choice?** Start pgvector (<1M), move Qdrant (<100M), Milvus/Zilliz (>100M or HA), Pinecone if managed/SOC2 needed fast.
- **Quantization choice?** Hopper/Blackwell: FP8/NVFP4; Ampere: INT8/AWQ; Ada/consumer: GGUF/INT4; avoid FP16 for large tiers unless quality demands.
