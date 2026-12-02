# Changelog

All notable changes to **MCP Server Forge** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [v2.1.0] - 2026-12-02

### Added
- **Real-World 66-Operation Enterprise OpenAPI 3.1 Sharded Benchmark (`spec/cloud-ops-enterprise.openapi.yaml`, `spec/cloud-ops-workflows.yaml`, `scripts/benchmark_wild_openapi.py`, `tests/forge/test_wild_enterprise_benchmark.py`, `docs/BENCHMARKS.md`):**
  - End-to-end Stages 1–5 benchmark across `6` domain shards (`68` total tools, `47.18s`), exercising cyclic `$ref`s, `allOf`/`oneOf` polymorphism, `24` noisy fields/resource, `3` mixed `securitySchemes` (`bearerAuth`, `adminApiKey`, `billingOAuth` OAuth2 `clientCredentials`) + unauthenticated health routes, `<= 15`-tool `client_profiles`, and zero-POA&M OSCAL `1.1.2` attestation.

### Fixed
- **Codegen Multi-Line `Field(...)` Wrapping & OAuth2 `token_url_env` Test Harness (`forge/codegen.py`, `tests/contract/test_forge_contract.py`, `golden-template/`, `scripts/validate_mcp.py`):**
  - Wrapped generated nested input model `Field(...)` declarations exceeding 95 chars to eliminate Ruff `E501` failures on long schema descriptions.
  - Seeded `*_URL` / `TOKEN_URL` env vars with `https://auth.test.internal/oauth/token` and scoped `respx.route(host="api.test.internal")` mocks so `oauth2_client_credentials` shards pass Stage 4 contract and unit tests out of the box.

## [v2.0.1] - 2026-11-25

### Fixed
- **Linux `bubblewrap` (`bwrap`) Probe & Defense-in-Depth Host-Agent Tests (`forge/sandbox.py`, `forge/orchestrator.py`, `tests/forge/test_host_agent_mode.py`):**
  - `probe_kernel_sandbox_capability()` now probes Linux `bwrap` with the full `build_linux_bwrap_command` namespace set (`--die-with-parent`, `--ro-bind / /`, `--dev /dev`, `--unshare-pid`, `--proc /proc`, `--tmpfs /tmp`, `--unshare-net`) so restricted AppArmor/container environments are detected accurately before Stage 3 invocation.
  - Ordered `extra_writable_paths` binds ahead of `/tmp` script `--ro-bind` mounts and enabled `PYTHONDONTWRITEBYTECODE=1` for read-only root Python execution.
  - Updated `test_t7_tamper_detection_aborts_and_restores_locked_files` to assert both secondary SHA-256 `TamperDetectionError` restoration (`sandbox_policy="off"`) and primary kernel mount `EROFS`/`EPERM` blocking (`sandbox_policy="auto"`).

## [v2.0.0] - 2026-11-21

### Added
- **Milestone M5 — Composite Intent Workflows & Active Toolset Profiles (`W5.1`, `MCP-005`):**
  - `forge/workflows.py`, `forge/ingest_openapi.py`, `forge/codegen.py`: Declarative multi-endpoint workflow compiler supporting OpenAPI root `x-mcp-workflows` and sidecar `--workflows forge-workflows.yaml`. Validates acyclic `$steps.<id>.<path>` DAGs, runs independent upstream HTTP calls concurrently via `asyncio.gather()` over the pooled `httpx.AsyncClient` while awaiting data-dependent waves sequentially, lifts unbound required parameters cleanly, routes per-step OpenAPI `security` overrides via `RouteDispatchAuth`, and projects a unified typed Pydantic `BaseModel` (`outputSchema`).
  - `forge/workflows.py` & `forge/orchestrator.py`: Adds `--toolset-budget` (`1..15`, default `15`) and emits role-partitioned `client_profiles` (`read-only` vs. `mutating-ops`) in `forge-suite-artifacts.json` so every mounted client profile strictly respects the `<= 15`-tool active context ceiling.
- **Milestone M5 — Host OS Kernel Sandboxing & Recorded Contract Fixture Replay (`W5.2`, `MCP-002` / `MCP-008`):**
  - `forge/sandbox.py` & `forge/orchestrator.py`: Wraps host `--execution-mode agent` subprocesses (`--sandbox-policy auto|required|off`) in macOS XNU Seatbelt (`sandbox-exec`) or Linux `bubblewrap` (`bwrap`), blocking host credential directories (`~/.ssh`, `~/.aws`, `~/.gnupg`, `~/.config/gh`, `~/.kube`), denying outbound network by default, locking the forged workspace read-only (even under `/tmp`), and carving out write access strictly to `src/tools/`, `tests/unit/`, and `README.md` alongside `0444` + SHA-256 tamper restoration.
  - `scripts/validate_mcp.py` & `golden-template/scripts/validate_mcp.py`: Adds `--fixtures-dir` (and automatic `tests/fixtures/*.json` discovery) Recorded Contract Fixture Replay checking upstream JSON payloads for schema drift with exact JSONPath diagnostics (`$.severity: undocumented null ...`) and replaying live MCP tool calls over `respx`.
  - `forge/oscal_attestation.py`: Closes **`POAM-FORGE-W5.2`** (`NIST SC-39` Process Isolation -> `satisfied`, `0` open POA&M items) when container, deterministic `--local`, or kernel-sandboxed `agent` execution is active, while honestly re-opening `POAM-FORGE-W5.2` if `--sandbox-policy off` disables host sandboxing.

## [v1.4.0] - 2026-11-19

### Added
- **Milestone M4 — Wild OpenAPI 3.x Resilience & Dual-Axis Payload Bounding (`MCP-003` / `MCP-004`):**
  - `forge/ingest_openapi.py` (`W4.1`): Cycle-safe `schema_ancestors` `$ref` resolution breaking recursive object references (`User.manager -> User`) into shallow `{id}` stubs while preserving diamond `$ref` reuse, plus path-confined relative YAML/JSON `$ref` bundling inside `spec_dir.resolve()`.
  - `forge/projection.py` (`W4.2`): `flatten_composed_schema()` merging `allOf` and nullable/polymorphic `oneOf`/`anyOf` schemas, plus data-carrier array field preservation (`datapoints`, `rows`, `series`, `events` outranking `*_at` timestamps).
  - `forge/codegen.py` & `tests/contract/test_forge_contract.py` (`W4.3`): Typed `requestBody` synthesis for `float`, `Literal[...]` enums, `list[T]`, and nested `<Tool><Param>Input(BaseModel)` inputs, plus schema-aware contract test argument generation.
  - `src/server.py` & `golden-template/src/server.py` (`W4.4`): Dual-axis `bound_structured_content()` in `ForgeResponseLimitingMiddleware` slicing high-cardinality short-string arrays (`list[:k]`) *before* conservative `ensure_ascii=True` UTF-8 string truncation—closing `POAM-FORGE-W4.4` (`NIST SC-5` → `satisfied`).
- **Milestone M3.5 — Stage 5 NIST OSCAL `1.1.2` Attestation (`--emit-oscal`, `forge/oscal_attestation.py`):**
  - Emits deterministic UUIDv5 `oscal/{component-definition,ssp,assessment-results,poam}.json` and rendered `SSP.md` grounded in NIST SP 800-53r5 Update 1 (`bsommers/security-controls`), NIST COSIS use cases (`UC-AGENT-SINGLE`, `UC-AGENT-MULTI`, `UC-DEV`), and `bsommers/secure-design-patterns` (`MCP-001`–`MCP-008`), verified by `verify_oscal_policy_gate()`.
- **Ecosystem Strategic Assessment & Pattern Docs (`docs/ECOSYSTEM_VALUE_AND_RELEVANCE.md`, `docs/SECURE_DESIGN_PATTERNS.md`).**

## [v1.3.0] - 2026-11-18

### Added
- **Milestone M3 — Per-Operation OpenAPI Security Overrides (`src/auth.py`, `forge/ingest_openapi.py`):**
  - Extracts all declared `components.securitySchemes` along with root and per-operation `security` overrides (including unauthenticated `security: []` endpoints and per-operation OAuth2 scope profiles).
  - Adds `RouteDispatchAuth(httpx.Auth)` in `src/auth.py` (and `golden-template/src/auth.py`) to dispatch server-bound credentials per `(method, path)` or `forge_auth_scheme` request extension over the shared lifespan `httpx.AsyncClient` pool.
- **Milestone M3 — Automated Multi-Tag Suite Sharding (`forge/ingest_openapi.py`, `forge/orchestrator.py`):**
  - Adds `plan_openapi_shards()`, `run_sharded_forge_pipeline()`, and `--auto-split-tags` CLI flag to partition large (`> 15`-operation) OpenAPI specs by tag (and `<= 15`-tool chunks) into verified sub-servers with a unified `forge-suite-artifacts.json` `mcpServers` bundle and per-shard pruned `auth_schemes`.
- **Hardened GitHub Actions CI & GitHub Pages Deployment (`.github/workflows/ci.yml`, `.github/workflows/pages.yml`):**
  - Added SHA-pinned, least-privilege (`permissions: contents: read`, `persist-credentials: false`, `cancel-in-progress: true`) 5-gate CI verification and automated GitHub Pages deployment for `docs/index.html`.

## [v1.2.0] - 2026-11-18

### Added
- **Milestone M1 — High-Signal `2xx` Response Schema Projection (`forge/ingest_openapi.py`, `forge/projection.py`, `forge/codegen.py`):**
  - Preserves resolved OpenAPI `200`/`201`/`202` `application/json` `response_schema` definitions, `x-mcp-fields` dotted-path allowlists, and `--max-output-fields` (`1..20`, default `8`) in `forge-manifest.json`.
  - Ranks and trims bloated 100-field upstream payloads down to top-`N` high-signal scalar/flattened fields (`commander.name -> commander`) and synthesizes typed `<Tool>Item` + `<Tool>Response` (`items`, `next_cursor`, `total_returned`) envelopes for paginated collections—eliminating raw `data: dict[str, Any]` passthrough in `--local` mode.
- **Milestone M2 — Docker-Free Host-Agent Mode & SHA-256 Lock Guard (`forge/orchestrator.py`):**
  - Adds `--execution-mode agent` and `--agent-cmd` (`{prompt_file}`, `{workspace}`) seeded from M1 projected tools and verified across up to 3 `scripts/validate_mcp.py` self-healing iterations without requiring Docker.
  - Enforces `0444` read-only permissions and pre/post SHA-256 digest checks (`snapshot_locked_digests`, `enforce_and_verify_locked_digests`, `TamperDetectionError`) with automatic baseline restoration if any locked Golden Template file is touched.
- **Milestone Roadmap & Plan 01 (`docs/ROADMAP.md`, `docs/plans/01-high-signal-codegen-and-agent-refinement.md`):**
  - Added `M0`–`M3` roadmap, gap matrix, and exhaustive test suites `tests/forge/test_schema_projection.py` and `tests/forge/test_host_agent_mode.py`.

## [v1.0.0] - 2026-11-17

### Added
- **Stage 1 OpenAPI 3.x Normalizer (`forge/ingest_openapi.py`):**
  - Parses YAML and JSON OpenAPI 3.x specifications into deterministic `forge-manifest.json` files targeting MCP `2026-07-28`.
  - Inlines internal `#/components/...` `$ref` pointers (depth cap `<= 25`, RFC 6901 `~0`/`~1` unescaping) and rejects external `$ref` URIs to prevent SSRF and schema DoS.
  - Enforces a `<= 15` tool context budget per server with `--tag-filter` domain slicing.
  - Infers `ToolAnnotations` (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`) from HTTP verb semantics and extracts 6 upstream authentication modes (`none`, `bearer`, `basic`, `api_key_header`, `api_key_query`, `oauth2_client_credentials`).
- **Hardened FastMCP 4.x Golden Template (`src/`, `golden-template/`):**
  - `src/auth.py`: Server-bound `httpx.Auth` factory enforcing the MCP `2026-07-28` Token Passthrough Prohibition.
  - `src/deps.py`: Lifespan `httpx.AsyncClient` injection via `Depends(get_http_client)` (`ApiClient`) hidden from LLM-facing `inputSchema`, plus `request_json()` mapping upstream HTTP `401`/`403`/`404`/`429`/`5xx` and network timeouts to actionable `ToolError` (`isError: true`).
  - `src/server.py`: Structured `stderr` JSON logging (`SEP-2577` compliant), `FileSystemProvider` zero-circular-import tool discovery, and `ForgeResponseLimitingMiddleware` preserving JSON Schema `2020-12` `outputSchema` while bounding oversized payloads (`32,768` bytes default).
  - `respx/`: Strictly-typed first-party offline `httpx` transport mock library supporting `@respx.mock`, route matchers, call history inspection, and dynamic response overrides without network access.
- **Stages 2–5 Self-Healing Orchestrator & Deterministic Synthesizer (`forge/orchestrator.py`, `forge/codegen.py`):**
  - Supports both hardened Docker container sandboxing (`--cap-drop=ALL`, `:ro` root mount with `:rw` overlays on `src/tools/`, `tests/unit/`, `README.md`, and `--network=none` Stage 4 validation) and `--local` (`--execution-mode local`) deterministic offline code generation.
  - Up to `MAX_HEAL_ITERATIONS = 3` automated self-healing retries fed by validator diagnostics.
  - Stage 5 `forge-release-artifacts.json` emission with `mcpServers` client configuration and `requires_appsec_destructive_signoff` governance metadata.
- **Reference Acme Incident Management MCP Server (`src/tools/*.py`) & Specs (`spec/`):**
  - 5 stateless MCP `2026-07-28` tools (`get_incident`, `list_incidents`, `create_incident` with RFC 9110 `x-mcp-header: Idempotency-Key`, `update_incident_status`, `delete_incident`).
  - Sample OpenAPI 3.1 specifications (`spec/acme-incidents.openapi.yaml` and `spec/cloud-billing.openapi.json`).
- **5-Gate Verification Suite (`scripts/validate_mcp.py`, `tests/`):**
  - Ruff + Bandit (`S`) + print ban (`T20`), `mypy --strict`, AST security & `SEP-2577` deprecation audit, `pytest` contract/unit/pipeline suite (`100.0%` branch coverage on `src/tools/`), and live subprocess `PythonStdioTransport` `server/discover` (`2026-07-28`) verification.
- **Khazad-dûm Forge Visual Kit, Live Build Dashboard & Documentation Suite:**
  - Deterministic Khazad-dûm Dwarven Forge SVG + PNG generator (`scripts/render-graphics.py`), illustrated forge artworks (`docs/assets/`), GitHub Pages interactive showcase (`docs/index.html`), live build telemetry dashboard (`dashboard/index.html`), and 5-chapter User Guide (`docs/user-guide/`).

### Security
- Enforced MCP `2026-07-28` Token Passthrough Prohibition via server-bound `httpx.Auth` environment variable resolution (`src/auth.py`).
- Blocked external `$ref` SSRF vectors and bounded local `$ref` recursion depth (`<= 25`) in `forge/ingest_openapi.py`.
- Enforced static AST bans on unsafe imports (`os`, `sys`, `subprocess`, `socket`, `shutil`, `pathlib`, `ctypes`, `pickle`, `importlib`), builtins (`eval`, `exec`, `compile`, `open`, `__import__`, `print`), `SEP-2577` deprecated methods, and prompt-injection docstrings in `scripts/validate_mcp.py`.
- Added Stage 5 `requires_appsec_destructive_signoff` governance metadata for mutating/destructive tools (`forge-release-artifacts.json`).

### Verified
- `.venv/bin/python scripts/validate_mcp.py` -> **PASS** (all 5 gates: Ruff, `mypy --strict`, AST/SEP-2577 audit, Pytest `>=85%` branch coverage gate with `100.0%` achieved on `src/tools/`, and subprocess `stdio` `server/discover` on MCP `2026-07-28`).
