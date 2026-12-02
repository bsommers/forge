"""Empirical Real-World Wild OpenAPI 3.1 Sharded Forge Benchmark Runner (v2.1.0)."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from forge.orchestrator import run_sharded_forge_pipeline  # noqa: E402
from forge.oscal_attestation import verify_oscal_policy_gate  # noqa: E402


def run_benchmark(
    output_dir: Path | None = None,
    *,
    toolset_budget: int = 15,
    max_output_fields: int = 8,
) -> dict[str, Any]:
    """Run end-to-end sharded forge + OSCAL 1.1.2 attestation over cloud-ops-enterprise."""
    spec_path = ROOT / "spec" / "cloud-ops-enterprise.openapi.yaml"
    workflows_path = ROOT / "spec" / "cloud-ops-workflows.yaml"
    golden_template = ROOT / "golden-template"
    prompt_file = ROOT / "forge" / "AGENT_SYSTEM_PROMPT.md"

    def _exec(target_dir: Path) -> dict[str, Any]:
        t0 = time.perf_counter()
        suite = run_sharded_forge_pipeline(
            spec_path=spec_path,
            server_name="cloud-ops",
            golden_template_dir=golden_template,
            system_prompt_path=prompt_file,
            output_dir=target_dir,
            agent_image="unused",
            validator_image="unused",
            registry_prefix="ghcr.io/bsommers",
            execution_mode="local",
            max_output_fields=max_output_fields,
            emit_oscal=True,
            workflows_path=workflows_path,
            toolset_budget=toolset_budget,
        )
        elapsed_sec = round(time.perf_counter() - t0, 2)

        oscal_checks: list[dict[str, Any]] = []
        for shard in suite["shards"]:
            shard_dir = target_dir / shard["workspace"]
            oscal_dir = shard_dir / "oscal"
            ssp = json.loads((oscal_dir / "ssp.json").read_text(encoding="utf-8"))
            sar = json.loads((oscal_dir / "assessment-results.json").read_text(encoding="utf-8"))
            poam = json.loads((oscal_dir / "poam.json").read_text(encoding="utf-8"))
            gate_errors = verify_oscal_policy_gate(ssp, sar, poam)
            open_poams = len(poam["plan-of-action-and-milestones"].get("poam-items", []))
            oscal_checks.append(
                {
                    "shard": shard["server_name"],
                    "tool_count": shard["tool_count"],
                    "gate_errors": gate_errors,
                    "open_poam_items": open_poams,
                }
            )

        profiles_summary = {
            str(pdata["profile_name"]): {
                "role": pdata["role"],
                "total_tools": pdata["total_tools"],
                "within_budget": int(pdata["total_tools"]) <= toolset_budget,
            }
            for pdata in suite["client_profiles"]
        }

        return {
            "spec": spec_path.name,
            "elapsed_seconds": elapsed_sec,
            "total_shards": suite["total_shards"],
            "total_tools": suite["governance"]["total_tools"],
            "toolset_budget": toolset_budget,
            "client_profiles": profiles_summary,
            "oscal_checks": oscal_checks,
        }

    if output_dir is None:
        with tempfile.TemporaryDirectory(prefix="forge-wild-bench-") as tmp:
            return _exec(Path(tmp))
    return _exec(output_dir)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run 66-op Enterprise OpenAPI Forge Benchmark")
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--toolset-budget", type=int, default=15)
    parser.add_argument("--max-output-fields", type=int, default=8)
    args = parser.parse_args(argv)

    report = run_benchmark(
        args.output_dir,
        toolset_budget=args.toolset_budget,
        max_output_fields=args.max_output_fields,
    )
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
