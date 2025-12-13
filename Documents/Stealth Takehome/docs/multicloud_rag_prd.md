ABOUTME: Combined PRD + implementation guide for multi-cloud, multi-tier RAG platform.
ABOUTME: Consolidates assignment, model outputs, and Sohail's experience/resume into an implementable plan.

# Page 1 — Problem Definition & Scope
- **Goal**: Deliver a production-grade RAG platform that serves four LLM size tiers (~2B, ~16-20B, ~100B, ~400-500B) across four infrastructure tiers (hyperscaler; GPU-native cloud; serverless GPU/RunPod; on-prem from 2-node to 5,000-GPU rack-scale) while handling heterogeneous GPUs (B200, H100/H200, A100 40/80GB, L40S/A6000, RTX 4090) and providing a single developer-facing API surface.
- **What this document implements**: A unified PRD + engineering guide that specifies requirements, architecture, onboarding runbooks per cloud tier, routing/scheduling algorithms, RAG pipeline design, observability/SRE, security, CI/CD, cost model, and a 16-week execution plan. No code is shipped yet; this is the implementation blueprint.
- **Success criteria** (tier-aware):
  - P99 first-token latency: Tier1 (2B/Edge) < 100-500ms depending on hardware; Tier2 (7-20B) < 300-500ms; Tier3 (65-100B) < 1s; Tier4 (400-500B) < 2s.
  - Availability ≥ 99.9% for API; cell-based isolation to keep blast radius small.
  - Cost efficiency: ≤ $0.01 per 1K tokens for Tier1-2; dynamic tier selection to cap spend; 40%+ savings vs single-cloud baselines via multi-cloud routing.
  - Observability: full traces (API→retrieval→LLM), GPU telemetry, audit logs; alert rules defined.
  - Security: RBAC/ABAC, PII redaction, encrypted storage, policy-driven data egress.
- **Personalization (Sohail)**: Design leans on Sohail's proven patterns from Wendy's (sub-500ms P99 routing with vLLM/TensorRT/Vertex AI) and JPMorgan (multi-tenant streaming with PII redaction and backpressure). Go and Python are primary implementation languages to align with past Go operator work and async Python inference services.

# 2. Personas & User Journeys
- **App Developer**: Calls `/v1/rag/chat/completions` (streaming) and `/v1/embeddings`; wants low latency and predictable costs.
- **ML Engineer**: Registers models, tunes retrieval/reranking, runs offline/online evals.
- **Platform/SRE**: Onboards clusters, watches SLOs, runs playbooks during incidents.
- **Security/Compliance**: Audits data movement, enforces egress and PII policies.
- **Journeys**: (1) Onboard new cluster (AWS/CoreWeave/RunPod/on-prem) into Fleet Manager; (2) Publish corpus via ingestion + ACL tagging; (3) Deploy model tier to selected clusters; (4) Serve traffic with policy-aware router; (5) Observe/mitigate incidents with traffic shifting + circuit breakers.

# 3. Functional Requirements
- RAG pipeline: connectors → extraction → chunking → embeddings → vector DB → retrieval (dense + keyword) → reranking → prompt assembly → streaming generation with citations and guardrails.
- Model serving: OpenAI-compatible chat/completions; embedding endpoint; multi-backend routing (vLLM, TensorRT-LLM, managed APIs) with tier selection by cost/latency/quality.
- Scheduling: batch (ingestion/indexing) via Kueue/Volcano; online routing with SLO/cost/residency constraints; admission control and hedged requests.
- Multitenancy: per-tenant corpora, quotas/budgets, isolation (namespaces/queues), audit logs.
- Control plane vs data plane: global intent + policy; per-cell execution to avoid cross-region hot paths.

# 4. Non-Functional Requirements
- Availability 99.9%+; cell isolation; no global SPoF on hot path.
- Latency: streaming-first; persistent connections and backpressure handling.
- Security: encryption in transit/rest; PII redaction before model calls; tenant-specific egress rules.
- Compliance: SOC2-ready defaults; GDPR residency support via regional cells; PCI/HIPAA patterns documented.
- Cost: publish per-tier cost/1K tokens; enforce budgets; route to cheapest eligible backend.

# 5. System Architecture (Control Plane vs Data Planes)
```mermaid
flowchart LR
 subgraph ControlPlane[Global Control Plane]
  FM[Fleet Manager]
  MR[Model Registry]
  PR[Policy & Quotas]
  GP[Global Placement Scheduler]
  RT[Routing Config]
  EV[Eval Orchestrator]
 end
 subgraph CellA[AWS/GCP/Azure]
  GW[API Gateway]
  RR[Request Router]
  MS[Model Serving Pool]
  RS[Retrieval Service]
  ES[Embedding Service]
  VDB[(Vector DB)]
  OBJ[(Object Store)]
  Q[Job Queue (Kueue/Volcano)]
  OBS[Metrics/Logs/Tracing]
 end
 subgraph CellB[CoreWeave/Scaleway]
  GW2[API]
  RR2[Router]
  MS2[Serving]
  VDB2[(Vector DB)]
  Q2[Queue]
 end
 subgraph CellC[RunPod/Modal]
  GW3
  MS3
 end
 subgraph CellD[On-Prem Rack/Region]
  GW4
  MS4
  VDB4[(Vector DB)]
 end
 FM --> CellA & CellB & CellC & CellD
 MR --> MS & MS2 & MS3 & MS4
 PR --> RR & RR2
 GP --> RT
 RT --> GW & GW2 & GW3 & GW4
 RS <--> VDB
 RR --> MS
 OBS --> ControlPlane
```
- **Rationale**: Cells isolate failures and respect residency; control plane only manages intent, not synchronous calls.

# 6. Model Tiers (unified from both model outputs)
| Tier | Params | Primary Use | Target P99 TTFT | Engine | Hardware & Parallelism | Quantization |
| --- | --- | --- | --- | --- | --- | --- |
| **S (Edge)** | 2-3B | Simple Q&A, classification | 100-500ms | vLLM; optional llama.cpp CPU | RTX 4090 / L40S / A6000; TP=1; pack via MIG/fractions | AWQ INT4 / GGUF Q4_K_M |
| **M (Standard)** | 7-20B | RAG, code assist | 300-500ms | vLLM (FP8 on Hopper) or TensorRT-LLM for throughput | A100-40GB (TP=1-2) or 2×A6000 (TP=2) | FP8 on Hopper; AWQ INT4 on Ampere |
| **L (Power)** | 65-100B | Complex reasoning, long context | ≤1s | vLLM with tensor+pipeline; TensorRT-LLM | 2×H100-80GB (TP=2) or 4×A100-80GB (TP=4) | FP8 weights + FP8 KV cache |
| **XL (Frontier)** | 400-500B | Premium research/agentic | ≤2s with admission control | TensorRT-LLM or vLLM + Ray | 8×H100 or 4×B200; TP=8 intra-node, PP=2-4 inter-node; NVLink + IB/NDR | FP8 or NVFP4 (Blackwell); FP4 KV cache |
- **Cross-cutting**: Continuous batching, prefix/paged attention, KV-cache budgets per tier, admission control for long prompts.

# 7. GPU Architecture Support & Placement
- Model resources expressed as **GPU flavors**: `gpu.mem_gb`, `gpu.arch` (blackwell/hopper/ampere/ada), `gpu.interconnect` (nvlink/nvswitch/pcie), `gpu.fp8`, `gpu.nvfp4`, `gpu.mig`.
- Placement favors: NVSwitch/NVLink for TP>1; avoid spanning racks for XL; MIG/fractions for Tier S density; cost weights per flavor.
- Quantization by arch: NVFP4/FP8 (B200), FP8 (H100/H200), INT8/INT4 (A100/A6000), GGUF/INT4 (RTX 4090).

# 8. Infrastructure Tiers & Onboarding
## 8.1 Hyperscaler (AWS/GCP/Azure)
- Provision GPU EKS/GKE/AKS cluster near data; VPC/subnets with private egress.
- Install NVIDIA GPU Operator; enable DCGM exporter.
- Deploy platform Helm charts via Argo CD.
- Example (AWS):
  ```bash
  helm repo add nvidia https://nvidia.github.io/gpu-operator
  helm install --wait gpu-operator nvidia/gpu-operator -n gpu-operator --create-namespace
  ```
- Node types: p5.48xlarge (H100), p4d.24xlarge (A100), g5 for Tier S/M.
- Autoscaling: Karpenter/Cluster Autoscaler with GPU labels; quota per tier.

## 8.2 GPU-Native Cloud (CoreWeave, Scaleway)
- Treat as first-class cells; Kubernetes provided.
- Affinity for H100/H100 NVL for Tier L/XL; MIG/consumer for Tier S.
- Example deployment snippet (CoreWeave H100):
  ```yaml
  nodeSelector:
    gpu.nvidia.com/class: H100_NVLINK
  containers:
  - name: vllm
    image: vllm/vllm-openai:latest
    resources:
      limits:
        nvidia.com/gpu: 2
    args:
    - --model=meta-llama/Llama-3.1-70B-Instruct
    - --tensor-parallel-size=2
    - --quantization=fp8
  ```

## 8.3 Serverless / Smaller GPU Providers (RunPod, Modal)
- Use dedicated pods for steady Tier S/M; serverless endpoints for bursty or non-critical batch.
- Boot expectations: ~37s RunPod dedicated; sub-second Modal with snapshots.
- Register endpoints with Fleet Manager; constrain by residency/policy.

## 8.4 On-Prem (2-node starter and 5,000-GPU rack scale)
- **Starter (2 nodes / 8 GPUs)**: kubeadm/RKE2; GPU Operator; MetalLB; MinIO + Postgres; simple L2 network.
- **Rack-scale (500 GPUs/rack, 10 racks, NYC+SF)**: treat each rack as a cell; NVSwitch/NVLink within rack; IB HDR/NDR between; async replication of indexes/metadata; avoid cross-rack model shards; independent control planes per region with async state sync.

# 9. Scheduling & Routing
## 9.1 Batch scheduling (ingestion/indexing)
- Kueue or Volcano with per-tenant queues; enforce quotas via ClusterQueue; gang scheduling for multi-GPU jobs.

## 9.2 Online routing (per request)
- Inputs: policy (regions, tiers, cost caps), request shape (context len, tools), live metrics (P99 TTFT, queue depth, health, cost/token).
- Algorithm (hybrid from both docs):
  ```python
  def route(req, policy, backends, metrics):
      eligible = [b for b in backends
                  if b.region in policy.allowed_regions
                  and b.tier in policy.allowed_tiers
                  and b.supports(req.context_len, req.tools)]
      scored = []
      for b in eligible:
          if metrics.p99_ftl(b) > policy.ftl_slo_ms * 0.9:
              continue
          score = (
              -0.30 * metrics.p99_ftl(b)    # latency
              -0.25 * metrics.queue(b)
              -0.15 * metrics.gpu_util(b)
              -0.15 * metrics.cost_per_tok(b)
              +0.15 * metrics.health(b)
          )
          scored.append((score, b))
      chosen = softmax_pick(scored)
      return hedge(chosen, scored, policy) if policy.hedge else [chosen]
  ```
- Circuit breaker: open after 3 failures or consecutive P99 breaches; half-open after cooldown; remove from pool until healthy.
- UI: Routing Policy Editor (allowed tiers, max cost/1K tokens, hedging), Cluster Capacity dashboard (GPU inventory/utilization), Model Deployment view (placement + SLO).

# 10. RAG Pipeline
- **Ingestion**: connectors (S3/GCS/Azure, HTTP, Git, DB); parsing (LlamaParse/Unstructured); chunking (semantic or recursive); store text in object store; embeddings in vector DB with ACL tags.
- **Retrieval**: auth filter first (ABAC/RBAC); hybrid dense + BM25; reranking (Cohere v3, BGE-Reranker, Jina) with top-100→top-10; context assembly with token budget.
- **Generation**: system+tenant policy + citations; streaming; guardrails (PII redaction pre-LLM; post-gen policy checks).
- **Evaluation**: offline nightly test sets per corpus; pre-deploy regression gates; online shadow/canary with latency/cost deltas.
- **Telemetry per request**: tenant/user, request_id, model_id, backend_cluster, tokens in/out, latency breakdown, cache hits, retrieval stats, safety flags.

# 11. Observability, Reliability, Operations
- **Metrics**: Prometheus scrape of API/router, retrieval, vLLM/TensorRT, vector DB; DCGM GPU metrics; business KPIs (cost/1K tokens, error rate, P99 by tier).
- **Tracing**: OpenTelemetry end-to-end; include backend choice and context token counts.
- **Logging**: JSON structured; token logs optional and policy-controlled.
- **Alert rules** (examples): high queue depth, P99 > tier SLA, GPU memory >95%, XID errors, vector DB latency spikes.
- **Latency engineering**: persistent connections, WebSocket streaming with backpressure, circuit breakers, admission control for long prompts.
- **Runbooks**: cell onboarding smoke test (GPU node Ready, nvidia-smi, dcgm-exporter dashboards, Tier S load test); incident playbooks for tail latency spike, KV-cache OOM, vector DB degradation.

# 12. Security, Compliance, Multitenancy
- AuthN: OIDC for humans/services; mTLS where feasible.
- AuthZ: RBAC for platform actions; ABAC tags for document-level access at retrieval time.
- Data governance: per-tenant corpora; encrypted storage; explicit egress policies (some tenants forbid external APIs).
- PII redaction: pattern + ML detectors; redaction policy per tenant; log redaction decisions.
- Budgets/quotas: per-tenant cost/day, tokens/day, concurrent requests per tier; degrade to cheaper tier or queue when exceeded.
- Compliance patterns: SOC2 defaults; GDPR via regional deployment; HIPAA/PCI options with immutable audit logs and tokenization.

# 13. CI/CD, IaC, and Repo Structure
- **Mono-repo (recommended)** aligned with Sohail's Go/Python strengths:
  ```
  repo/
    docs/prd-implementation.md
    infra/terraform/{eks,coreweave,onprem}/modules
    infra/helm/platform/{api-gateway,request-router,model-serving,retrieval,embeddings,observability}/
    services/api-gateway/ (Go + chi/fiber, auth, rate-limit, tracing, proxy)
    services/inference-service/ (Python FastAPI + vLLM/TensorRT wrappers, router, circuit breaker)
    services/retrieval/ (Python, vector search, reranker)
    control-plane/{fleet-manager,model-registry,scheduler,policy-engine}
    libs/{auth,telemetry,rag}
    pipelines/{model-packaging,trtllm-build,eval}
    scripts/{bootstrap_cluster.sh,smoke_test.sh}
  ```
- CI/CD: PR checks (lint, unit, type, helm template); build/push images; integration tests on GPU test env; tag-based promotion to staging/prod via Argo CD progressive delivery.
- IaC: Terraform for cloud primitives; Helm for k8s; Argo CD/GitOps; pin GPU driver/CUDA versions; canary node pools for upgrades.

# 14. Cost & Capacity Planning
- GPU cost references (approx, 2025-12): AWS H100 ~$12.25/hr on-demand (~$7.35 1yr reserved); CoreWeave H100 ~$2.35/hr; RunPod H100 ~$4.69/hr; RTX 4090 ~$0.44-0.75/hr.
- Cost per 1K tokens (assuming FP8, 80% util): Tier1 ~ $0.0002 on 4090; Tier2 ~ $0.0016 on A100-40GB; Tier3 ~ $0.016 on 2×H100; Tier4 ~ $0.26 on 8×H100.
- Strategies: right-size tier to request; quantize where acceptable; dynamic tier routing; reserved/spot capacity; regional arbitrage constrained by residency/compliance.

# 15. Implementation Timeline (16 weeks)
- **Phase 1 (Weeks 1-4)**: Terraform baseline; Kubernetes with GPU Operator; deploy Tier2 model on hyperscaler; basic API gateway + monitoring.
- **Phase 2 (Weeks 5-8)**: RAG pipeline + multi-tier support; intelligent router; autoscaling and circuit breakers.
- **Phase 3 (Weeks 9-12)**: Multi-cloud onboarding (CoreWeave/RunPod + on-prem starter); Tier4 support; multi-region HA; load testing + security review.
- **Phase 4 (Weeks 13-16)**: Canary to prod; cost tuning; documentation; GA release.
- **Exit gates**: P99 per-tier SLAs met; 99.9% availability over 30 days; autoscaling <60s; budgets enforced.

# 16. Tradeoffs & Alternatives
- **Inference engines**: vLLM (flexible, default) vs TensorRT-LLM (throughput) vs SGLang (structured JSON) vs TGI (proto). Choose per model stability and ops overhead.
- **Schedulers**: Kueue (k8s native) vs Volcano (gang scheduling) vs Run:ai (commercial fractions). Start with Kueue; add Volcano if gang needs grow.
- **Vector DB**: Start with Postgres/pgvector (<1M vectors), move to Qdrant (<100M) or Milvus/Zilliz for 100M+; Pinecone if managed/SOC2 needed fast.
- **Orchestration**: Dagster (asset-first) vs Airflow (mature) vs Kubeflow (heavier). Begin with Dagster/Airflow depending on team preference.

# 17. Risks, Gaps, and Mitigations
- **HPC storage (GPFS/Lustre/WekaFS)** not in Sohail's recent stack; mitigate by pairing with infra SME, start with object store + NVMe for MVP before adopting distributed FS.
- **Blackwell NVFP4 specifics** may require vendor collaboration; start with H100/H200 FP8 baseline and add NVFP4 once validated.
- **Large on-prem federation** introduces network ops (IB HDR/NDR) beyond typical cloud experience; mitigate with vendor support and staging in single rack before multi-rack.
- **Compliance nuances (HIPAA/PCI)**: align with JPMorgan experience (audit trails, PII redaction), but validate with counsel before go-live; use feature flags for egress restrictions.

# 18. Appendix — Commands & Snippets
- vLLM serve (Tier2 FP8):
  ```bash
  vllm serve meta-llama/Llama-3.1-8B-Instruct \
    --quantization fp8 --max-model-len 32768 \
    --tensor-parallel-size 1 --enable-chunked-prefill
  ```
- Kueue queue example:
  ```yaml
  apiVersion: kueue.x-k8s.io/v1beta2
  kind: LocalQueue
  metadata:
    name: team-a-queue
    namespace: team-a
  spec:
    clusterQueue: gpu-batch
  ```
- GPU Operator install: see §8.1 command above.
- Health checks: `curl http://vllm-service:8000/health`, `curl http://vllm-service:8000/metrics | grep vllm`, `kubectl exec -it <pod> -- nvidia-smi`.
- Latency hedging toggle (config idea): `policy.hedge=true` for priority tenants; capped by budget.

# 19. Monday Morning Walkthrough (TL;DR for stakeholder readout)
1. We expose a single OpenAI-compatible API; routing picks the cheapest healthy backend that meets SLOs and policy.
2. Four model tiers map to four infra tiers; each cell is onboarded via Terraform + Helm and registered with Fleet Manager.
3. RAG pipeline is hybrid retrieval + rerank with per-tenant ACLs; PII redaction before model; streaming responses for perceived latency.
4. Observability: Prometheus/Grafana/DCGM + OTEL traces; alerting for queue depth, P99, GPU health; runbooks documented.
5. Security/compliance baked in (RBAC/ABAC, encrypted storage, audit logs); residency via regional cells.
6. Cost controls: budgets/quotas per tenant, dynamic tier routing, reserved/spot where allowed.
7. Execution plan: 16 weeks to GA with clear phase gates; aligns with Sohail's prior wins in Wendy's (<500ms P99 routing) and JPMorgan (PII-safe streaming at scale).
