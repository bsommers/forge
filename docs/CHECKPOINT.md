---
status: COMPLETE — all 1 -> A -> B -> C deliverables shipped and verified across all 4 repos
next: `.venv/bin/python scripts/validate_mcp.py`
depends: [security-controls, secure-design-patterns, security-assurance]
---

# Session Checkpoint — MCP Server Forge `v2.1.0` & 4-Repo Assurance Ecosystem

**Status:** COMPLETE — all queued milestones (**`1 -> A -> B -> C`**) shipped cleanly with **`✓` green** GitHub Actions across all four repositories.

---

## Done (with evidence)

### 1. `bsommers/forge` (`/Users/bill/src/swe/forge`, [`v2.1.0`](https://github.com/bsommers/forge/releases/tag/v2.1.0))
- **Step 1 (`v2.0.1` CI Fix):**
  - Updated `probe_kernel_sandbox_capability()` and `build_linux_bwrap_command()` in [sandbox.py](../forge/sandbox.py) to probe Linux `bwrap` with full namespace isolation flags and ordered `extra_writable_paths` binds.
  - Updated `test_t7_tamper_detection_aborts_and_restores_locked_files` in [test_host_agent_mode.py](../tests/forge/test_host_agent_mode.py) to cover both secondary SHA-256 `TamperDetectionError` restoration (`sandbox_policy="off"`) and primary kernel isolation (`sandbox_policy="auto"`).
  - Released [`v2.0.1`](https://github.com/bsommers/forge/releases/tag/v2.0.1); `ubuntu-latest` CI run `4688735...` (`4m30s`) **`✓` green**.
- **Step C (`v2.1.0` — 66-Operation Enterprise OpenAPI Benchmark):**
  - Added [cloud-ops-enterprise.openapi.yaml](../spec/cloud-ops-enterprise.openapi.yaml) (`66` ops across `6` domains, mutual cyclic `$ref`s, `allOf`/`oneOf`, `24` noisy fields/resource, `bearerAuth` + `adminApiKey` + `billingOAuth` OAuth2 `clientCredentials` + `security: []` health routes), [cloud-ops-workflows.yaml](../spec/cloud-ops-workflows.yaml), [benchmark_wild_openapi.py](../scripts/benchmark_wild_openapi.py), [test_wild_enterprise_benchmark.py](../tests/forge/test_wild_enterprise_benchmark.py), and [BENCHMARKS.md](BENCHMARKS.md).
  - Fixed two real-world codegen/test-harness bugs in [codegen.py](../forge/codegen.py), [test_forge_contract.py](../tests/contract/test_forge_contract.py), and [validate_mcp.py](../scripts/validate_mcp.py) (`Field(...)` multi-line wrapping > 95 chars; OAuth2 `token_url_env` URL seeding + `respx.route(host="api.test.internal")` scoping).
  - **Empirical Benchmark Result:** `6` shards (`68` total tools, `11–12` tools/profile `<= 15`), **`47.18s`** end-to-end Stages 1–5, `0` OSCAL gate errors, **`0` open POA&M items**.
  - **Verification:** `.venv/bin/python scripts/validate_mcp.py` -> `[PASS]`; `.venv/bin/python -m pytest -q` -> `64 passed`; `ruff` & `mypy --strict` -> `0` issues; GitHub Actions `CI — 5-...` on `v2.1.0` (`4689020...`, `5m34s`) & GitHub Pages (`28s`) -> **`✓` green**.

### 2. `bsommers/security-controls` (`/Users/bill/src/swe/security-controls`, [`v1.3.0`](https://github.com/bsommers/security-controls/releases/tag/v1.3.0))
- **Milestone `M2` (`v1.2.0`):** Added verbatim NIST `v1.1.2` schemas `schema/oscal_component_schema.json` & `schema/oscal_assessment-results_schema.json`, `build_oscal_component_definition()`, `build_oscal_assessment_results()`, generalized `validate_oscal_document_schema()`, CLI commands `export-component-def` & `export-sar`, and `tests/test_m2_component_and_sar.py`.
- **Milestone `M3` (`v1.3.0`):** Added `security-controls verify-bundle` (`--profile`, `--component-def`, `--sar`) and marked `M3` `done` in `docs/ROADMAP.md`.
- **Verification:** `scripts/validate_controls.py` (`[PASS]`), `ruff`, `mypy --strict`, `pytest -q` (`16 passed`), GitHub Actions CI (`4688843...`, `17s` / `15s`) -> **`✓` green**.

### 3. `bsommers/security-assurance` (`/Users/bill/src/swe/security-assurance`, [`v1.2.0`](https://github.com/bsommers/security-assurance/releases/tag/v1.2.0))
- Created SHA-pinned composite GitHub Action `action.yml` (`build-all`, `evaluate`, `opa check --strict`, `opa test -v`, `opa eval --fail-defined` on `manifest_guard` & `ssp_gate`), added `--fixtures-dir`/`--oscal-dir`/`--rendered-dir` CLI options, `action-selftest` in `.github/workflows/ci.yml`, and `tests/test_action_gate.py`.
- **Verification:** `scripts/validate_assurance.py` (`[PASS]`), `ruff`, `mypy --strict`, `pytest -q` (`9 passed`), GitHub Actions CI + `action-selftest` (`4688822...`, `18s` / `17s`) -> **`✓` green**.

### 4. `bsommers/secure-design-patterns` (`/Users/bill/src/swe/secure-design-patterns`)
- Clean on `main`, GitHub Actions CI (`4497300...`, `14s`) -> **`✓` green**.

---

## State & Cleanup

- All 4 repositories on `main` are clean, pushed to `origin` with release tags (`forge v2.1.0`, `security-controls v1.3.0`, `security-assurance v1.2.0`).
- Zero running background tasks or subagents.
