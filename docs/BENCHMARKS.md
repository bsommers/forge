# Empirical Benchmarks — MCP Server Forge (`v2.1.0`)

[← Back to Documentation Hub](README.md) · [Architecture](ARCHITECTURE.md) · [Checkpoint](CHECKPOINT.md)

## 1. Enterprise 66-Operation Wild OpenAPI 3.1 Sharded Benchmark

Evaluated with `scripts/benchmark_wild_openapi.py` against [`../spec/cloud-ops-enterprise.openapi.yaml`](../spec/cloud-ops-enterprise.openapi.yaml) and [`../spec/cloud-ops-workflows.yaml`](../spec/cloud-ops-workflows.yaml) (`--auto-split-tags --toolset-budget 15 --max-output-fields 8 --emit-oscal --local`):

- **Spec Complexity:** `66` OpenAPI 3.1 operations across `6` domain tags (`billing`, `deployments`, `health`, `iam`, `incidents`, `observability`), mutual cyclic `$ref`s (`ServiceNode <-> ServiceNode`, `Principal <-> OrgUnit`), `allOf` (`AuditEnvelope`) + `oneOf` (`DeploymentTarget`) polymorphism, data-carrier arrays (`datapoints`, `events`), `24` noisy metadata fields per resource, typed nested `POST`/`PUT`/`PATCH` request bodies, `3` mixed `securitySchemes` (`bearerAuth`, `adminApiKey`, `billingOAuth` OAuth2 `clientCredentials`) plus unauthenticated `security: []` health routes, and `2` multi-step `asyncio.gather()` workflows (`68` total MCP tools).
- **Total Wall-Clock Time (Stages 1–5 + 5-Gate Verification + OSCAL `1.1.2` Emission):** **`47.18s`** (`~7.86s` per shard on Apple Silicon, `0` failed verification attempts).

| Shard Server | Active Tools | Budget (`<= 15`) | Client Profile (`total_tools`) | OSCAL `1.1.2` Gate Errors | Open POA&M Items |
|--------------|-------------:|:----------------:|--------------------------------|--------------------------:|-----------------:|
| `cloud-ops-billing` | `11` | Pass (`<= 15`) | `cloud-ops-ops-1` (`11`) | `0` | `0` |
| `cloud-ops-deployments` | `12` | Pass (`<= 15`) | `cloud-ops-ops-2` (`12`) | `0` | `0` |
| `cloud-ops-health` | `11` | Pass (`<= 15`) | `cloud-ops-ops-3` (`11`) | `0` | `0` |
| `cloud-ops-iam` | `11` | Pass (`<= 15`) | `cloud-ops-ops-4` (`11`) | `0` | `0` |
| `cloud-ops-incidents` | `12` | Pass (`<= 15`) | `cloud-ops-ops-5` (`12`) | `0` | `0` |
| `cloud-ops-observability` | `11` | Pass (`<= 15`) | `cloud-ops-ops-6` (`11`) | `0` | `0` |
| **Total Suite** | **`68`** | **6 / 6 Shards** | **6 Profiles (`<= 15` each)** | **`0`** | **`0`** |

## 2. Reproducing Locally

```bash
.venv/bin/python scripts/benchmark_wild_openapi.py
.venv/bin/python -m pytest tests/forge/test_wild_enterprise_benchmark.py -q
```
