# MCP Server Forge — End-to-End Workflow Process

[← Back to Documentation Hub](README.md) · [Architecture](ARCHITECTURE.md) · [Benchmarks](BENCHMARKS.md)

This document captures the end-to-end **MCP Server Forge (`2026-07-28`)** execution and **Cross-Repo ATO Gate** workflow in ASCII, Mermaid, SVG, and PNG formats.

- **SVG Diagram:** [forge-ato-workflow.svg](assets/examples/forge-ato-workflow.svg)
- **PNG Diagram:** [forge-ato-workflow.png](assets/examples/forge-ato-workflow.png)

---

## 1. ASCII Workflow Process Diagram

```text
+------------------------------------------------------------------------------+
| INPUTS                                                                       |
|  - OpenAPI 3.x Spec (YAML/JSON; cycle-safe & relative $refs)                 |
|  - Optional workflows.yaml (x-mcp-workflows) & --fixtures-dir (JSON replay)  |
+--------------------------------------+---------------------------------------+
                                       |
                                       v
+------------------------------------------------------------------------------+
| STAGE 1: Normalize, Rank & Shard  (forge/ingest_openapi.py, workflows.py)    |
|  - Resolve $refs ($ref hops <= 25, JSON tree depth <= 128)                   |
|  - Compile x-mcp-workflows + partition --auto-split-tags (<= 15 tools/shard) |
|  - Emit forge-manifest.json + client_profiles                                |
+--------------------------------------+---------------------------------------+
                                       |
                                       v
+------------------------------------------------------------------------------+
| STAGE 2: Stage Workspace & SHA-256 Lock  (forge/orchestrator.py)             |
|  - Clone golden-template/ -> target output directory                         |
|  - chmod 0444 + LockedWorkspaceDigest SHA-256 on locked files:               |
|    src/{auth,deps,server}.py, tests/contract/, scripts/validate_mcp.py       |
+--------------------------------------+---------------------------------------+
                                       |
                      +----------------+----------------+
                      |                                 |
                      v (--local)                       v (--execution-mode agent)
+---------------------------------------+ +------------------------------------+
| STAGE 3A: Deterministic Codegen       | | STAGE 3B: Kernel-Sandboxed Agent   |
|  (forge/codegen.py, projection.py)    | |  (forge/sandbox.py, orchestrator)  |
|  - High-signal projection (<=8 flds)  | |  - Seed from Stage 3A scaffolding  |
|  - allOf/oneOf flatten, safe aliases  | |  - macOS sandbox-exec / Linux bwrap|
|  - Typed BaseModel inputs/outputs     | |  - Writes ONLY src/tools, unit, MD |
|  - Emits src/tools/*.py + unit tests  | |  - SHA-256 tamper check + <=3 heals|
+---------------------+-----------------+ +-----------------+------------------+
                      |                                     |
                      +------------------+------------------+
                                         |
                                         v
+------------------------------------------------------------------------------+
| STAGE 4: 5-Gate MCP 2026-07-28 Verification  (scripts/validate_mcp.py)       |
|  [1] Ruff lint & security   [2] Mypy --strict   [3] AST SEP-2577 & hygiene   |
|  [4] Pytest + respx + --fixtures-dir (>=85% branch cov)                      |
|  [5] Subprocess stdio server/discover & frame hygiene                        |
+--------------------------------------+---------------------------------------+
                                       | PASS
                                       v
+------------------------------------------------------------------------------+
| STAGE 5: OSCAL 1.1.2 Attestation  (forge/oscal_attestation.py --emit-oscal)  |
|  - Emit oscal/{ssp,assessment-results,component-definition,poam}.json        |
|  - Emit SSP.md + forge-release-artifacts.json                                |
+--------------------------------------+---------------------------------------+
                                       |
                                       v
+------------------------------------------------------------------------------+
| CROSS-REPO ATO GATE  (.github/workflows/ci.yml -> ato-gate / Local CLI)      |
|  1. security-controls verify-bundle --component-def (NIST 1.1.2 schema)      |
|  2. security-assurance action.yml (build-all, evaluate, opa check/test/eval) |
|     - manifest_guard.rego & ssp_gate.rego -> ato-status == PASS              |
+--------------------------------------+---------------------------------------+
                                       |
                                       v
+------------------------------------------------------------------------------+
| OUTPUT: Hardened FastMCP 4.x Server Bundle + Signed/Verified OSCAL Evidence  |
+------------------------------------------------------------------------------+
```

---

## 2. Mermaid Flowchart

```mermaid
flowchart TD
    IN["Inputs: OpenAPI 3.x Spec + Optional workflows.yaml / --fixtures-dir"]
    S1["Stage 1: Normalize & Shard<br/>($ref<=25, tree<=128, <=15 tools/shard)"]
    S2["Stage 2: Stage & Lock<br/>(golden-template + 0444 + SHA-256)"]
    S3A["Stage 3A (--local): Deterministic Codegen<br/>(projection, aliases, typed BaseModels)"]
    S3B["Stage 3B (--execution-mode agent): OS Sandbox<br/>(sandbox-exec / bwrap + tamper check)"]
    S4["Stage 4: 5-Gate Verification<br/>(Ruff, Mypy --strict, AST, Pytest>=85%, STDIO)"]
    S5["Stage 5 (--emit-oscal): OSCAL 1.1.2<br/>(SSP, SAR, Component-Def, POA&M, SSP.md)"]
    ATO["Cross-Repo ATO Gate<br/>(security-controls verify-bundle + OPA Rego v1)"]
    OUT["Hardened FastMCP 4.x Server + PASS Evidence"]

    IN --> S1 --> S2
    S2 -->|--local| S3A --> S4
    S2 -->|--execution-mode agent| S3B --> S4
    S4 -->|PASS| S5 --> ATO --> OUT
```
