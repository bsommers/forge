"""End-to-end 66-operation Wild Enterprise OpenAPI 3.1 Sharded Benchmark Test."""

from __future__ import annotations

from pathlib import Path

from scripts.benchmark_wild_openapi import run_benchmark


def test_wild_66_op_enterprise_benchmark_forges_all_shards_with_zero_poams(
    tmp_path: Path,
) -> None:
    report = run_benchmark(tmp_path / "forged_cloud_ops", toolset_budget=15, max_output_fields=8)

    assert report["total_shards"] == 6
    assert report["total_tools"] == 68
    assert report["toolset_budget"] == 15

    assert len(report["client_profiles"]) >= 1
    for pdata in report["client_profiles"].values():
        assert pdata["within_budget"] is True
        assert pdata["total_tools"] <= 15

    assert len(report["oscal_checks"]) == 6
    for check in report["oscal_checks"]:
        assert check["tool_count"] <= 15
        assert check["gate_errors"] == []
        assert check["open_poam_items"] == 0
