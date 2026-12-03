"""Unit tests validating the cross-repo ATO gate wiring in .github/workflows/ci.yml."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
CI_WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
SHA40_RE = re.compile(r"^[0-9a-f]{40}$")


def _load_ci_workflow() -> dict[str, Any]:
    data = yaml.safe_load(CI_WORKFLOW.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def test_ci_has_ato_gate_job() -> None:
    """Ensure .github/workflows/ci.yml defines the cross-repo ato-gate job."""
    workflow = _load_ci_workflow()
    jobs = workflow.get("jobs", {})
    assert "ato-gate" in jobs

    ato_steps = jobs["ato-gate"]["steps"]
    runs_text = "\n".join(str(step.get("run", "")) for step in ato_steps)
    uses_list = [str(step.get("uses", "")) for step in ato_steps if "uses" in step]

    assert "forge.orchestrator" in runs_text
    assert "--emit-oscal" in runs_text
    assert "security_controls.cli verify-bundle" in runs_text
    assert any(u.startswith("bsommers/security-assurance@") for u in uses_list)
    assert "ato-status" in runs_text


def test_ci_actions_are_sha_pinned_and_persist_credentials_false() -> None:
    """Ensure all actions are 40-char SHA-pinned and actions/checkout disables credentials."""
    workflow = _load_ci_workflow()
    jobs = workflow.get("jobs", {})
    assert jobs

    for job_name, job in jobs.items():
        for idx, step in enumerate(job.get("steps", [])):
            uses = step.get("uses")
            if uses is not None:
                assert "@" in uses, f"{job_name}.steps[{idx}] missing @SHA: {uses}"
                _, ref = uses.split("@", 1)
                assert SHA40_RE.match(ref), f"{job_name}.steps[{idx}] not 40-char SHA: {uses}"

                if uses.startswith("actions/checkout@"):
                    with_cfg = step.get("with", {})
                    assert with_cfg.get("persist-credentials") is False, (
                        f"{job_name}.steps[{idx}] must set persist-credentials: false"
                    )
                    if "repository" in with_cfg:
                        repo_ref = str(with_cfg.get("ref", ""))
                        assert SHA40_RE.match(repo_ref), (
                            f"{job_name}.steps[{idx}] cross-repo checkout ref not 40-char SHA: "
                            f"{repo_ref!r}"
                        )
