"""Regression tests for forge.codegen wild-schema and Ruff line-length edge cases."""

from __future__ import annotations

import ast
from typing import Any

from forge.codegen import render_tool_module, render_unit_tests


def test_codegen_sanitizes_python_keywords_and_keeps_wire_aliases() -> None:
    """Parameters and nested body fields named after Python keywords must compile cleanly."""
    tool_spec: dict[str, Any] = {
        "name": "create_compaction_job",
        "method": "POST",
        "path": "/jobs",
        "description": 'Create a job with "best" throughput settings and compaction options.',
        "parameters": [
            {
                "name": "from",
                "wire_name": "from",
                "in": "query",
                "required": False,
                "description": 'Filter starting "from" timestamp.',
                "schema": {"type": "string"},
            }
        ],
        "request_body_schema": {
            "type": "object",
            "properties": {
                "compaction": {
                    "type": "object",
                    "properties": {
                        "async": {
                            "type": "boolean",
                            "description": "Whether compaction runs asynchronously.",
                        },
                        "class": {
                            "type": "string",
                            "description": "Execution class tier.",
                        },
                    },
                },
                "endpoint": {
                    "type": "string",
                    "enum": [
                        "/v1/responses",
                        "/v1/chat/completions",
                        "/v1/embeddings",
                        "/v1/completions",
                        "/v1/moderations",
                        "/v1/images/generations",
                    ],
                },
            },
        },
        "response_schema": {
            "type": "object",
            "properties": {"id": {"type": "string"}, "status": {"type": "string"}},
        },
    }

    code = render_tool_module(tool_spec)
    ast.parse(code)
    assert "field_async: bool | None = Field(" in code
    assert 'alias="async"' in code
    assert "field_class: str | None = Field(" in code
    assert 'alias="class"' in code
    assert "ConfigDict(populate_by_name=True)" in code
    assert "model_dump(by_alias=True, exclude_none=True)" in code
    assert "field_from: Annotated[" in code
    for lineno, line in enumerate(code.splitlines(), start=1):
        assert len(line) <= 100, f"Line {lineno} exceeds 100 chars: {line}"


def test_codegen_long_tool_name_stays_within_ruff_line_length() -> None:
    """Long operationIds (>55 chars) must wrap docstrings and call_tool calls under 100 chars."""
    long_name = "listtheexternalkeyconfigsregisteredontheuser_sorganization_and_audit"
    tool_spec: dict[str, Any] = {
        "name": long_name,
        "method": "GET",
        "path": "/organization/external-key-configs",
        "description": (
            'Returns the "best" list of external key configurations registered on the org.'
        ),
        "parameters": [],
        "response_schema": {
            "type": "object",
            "properties": {
                "data": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {"id": {"type": "string"}},
                    },
                }
            },
        },
    }

    tool_code = render_tool_module(tool_spec)
    ast.parse(tool_code)
    for lineno, line in enumerate(tool_code.splitlines(), start=1):
        assert len(line) <= 100, f"Tool line {lineno} exceeds 100 chars: {line}"

    manifest: dict[str, Any] = {
        "server_name": "wild-org",
        "auth": {"type": "none"},
        "tools": [tool_spec],
    }
    test_code = render_unit_tests(manifest)
    ast.parse(test_code)
    for lineno, line in enumerate(test_code.splitlines(), start=1):
        assert len(line) <= 100, f"Test line {lineno} exceeds 100 chars: {line}"
