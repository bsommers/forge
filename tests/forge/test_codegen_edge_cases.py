"""Regression tests for forge.codegen wild-schema and Ruff line-length edge cases."""

from __future__ import annotations

import ast
import importlib.util
import re
from pathlib import Path
from typing import Annotated, Any

import pytest
from pydantic import Field, TypeAdapter, ValidationError

from forge.codegen import _sample_str_for_schema, render_tool_module, render_unit_tests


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


def test_codegen_emits_string_constraints_and_skips_invalid_cases(tmp_path: Path) -> None:
    """Emit min_length/max_length/pattern onto Field for str params and nested models."""
    long_pat = (
        "^(?:alpha|bravo|charlie|delta|echo|foxtrot|golf|hotel|india|juliet|kilo|lima)-[0-9]+$"
    )
    tool_spec: dict[str, Any] = {
        "name": "spinup_vm",
        "method": "POST",
        "path": "/vms/{vm_name}/spinup",
        "description": "Provision a named VM with validated identifier constraints.",
        "required_params": ["vm_name"],
        "parameters": [
            {
                "name": "vm_name",
                "wire_name": "vm_name",
                "in": "path",
                "required": True,
                "description": "Validated VM name identifier.",
                "schema": {
                    "type": "string",
                    "minLength": 1,
                    "maxLength": 64,
                    "pattern": "^[A-Za-z0-9][A-Za-z0-9_-]*$",
                },
            },
            {
                "name": "snap_id",
                "wire_name": "snap_id",
                "in": "query",
                "required": False,
                "description": "Optional snapshot identifier.",
                "schema": {
                    "type": "string",
                    "minLength": 2,
                    "maxLength": 32,
                    "pattern": "^[a-z0-9_-]+$",
                },
            },
            {
                "name": "env",
                "wire_name": "env",
                "in": "query",
                "required": False,
                "description": "Target environment enum literal.",
                "schema": {
                    "type": "string",
                    "enum": ["dev", "prod"],
                    "minLength": 1,
                    "pattern": "^[a-z]+$",
                },
            },
            {
                "name": "tenant_hdr",
                "wire_name": "tenant_hdr",
                "in": "header",
                "required": False,
                "description": "Optional tenant header mirrored via x-mcp-header.",
                "x-mcp-header": "X-Tenant-Id",
                "schema": {
                    "type": "string",
                    "minLength": 3,
                    "maxLength": 40,
                    "pattern": "^[a-z0-9-]+$",
                },
            },
            {
                "name": "bad_regex",
                "wire_name": "bad_regex",
                "in": "query",
                "required": False,
                "description": "Field with invalid regex pattern.",
                "schema": {
                    "type": "string",
                    "pattern": "[unclosed",
                    "minLength": 1,
                },
            },
            {
                "name": "long_pat",
                "wire_name": "long_pat",
                "in": "query",
                "required": False,
                "description": "Field with long regex pattern.",
                "schema": {
                    "type": "string",
                    "pattern": long_pat,
                },
            },
        ],
        "request_body_schema": {
            "type": "object",
            "properties": {
                "meta": {
                    "type": "object",
                    "properties": {
                        "tag": {
                            "type": "string",
                            "minLength": 3,
                            "maxLength": 16,
                            "pattern": "^[a-z0-9-]+$",
                            "description": "Resource tag label.",
                        },
                    },
                },
            },
        },
        "response_schema": {
            "type": "object",
            "properties": {"status": {"type": "string"}},
        },
    }

    code = render_tool_module(tool_spec)
    tree = ast.parse(code)
    for lineno, line in enumerate(code.splitlines(), start=1):
        assert len(line) <= 100, f"Line {lineno} exceeds 100 chars: {line}"

    # Required str and optional str | None emit constraints
    assert "min_length=1," in code
    assert "max_length=64," in code
    assert 'pattern="^[A-Za-z0-9][A-Za-z0-9_-]*$",' in code
    assert "min_length=2," in code
    assert "max_length=32," in code
    assert 'pattern="^[a-z0-9_-]+$",' in code
    # Nested model string field emits constraints
    assert "min_length=3," in code
    assert "max_length=16," in code
    assert 'pattern="^[a-z0-9-]+$",' in code
    # Invalid regex skipped while valid min_length kept
    assert "[unclosed" not in code
    # Long pattern wrapped cleanly across lines
    assert "pattern=(" in code
    # Literal enum must not emit pattern/min_length
    env_block = code.split("env: Annotated[", 1)[1].split("tenant_hdr: Annotated[", 1)[0]
    assert "pattern=" not in env_block
    assert "min_length=" not in env_block
    # Incompatible x-mcp-header default="" must skip minLength>0 and pattern not matching ""
    hdr_block = code.split("tenant_hdr: Annotated[", 1)[1].split("bad_regex: Annotated[", 1)[0]
    assert "min_length=" not in hdr_block
    assert "pattern=" not in hdr_block
    assert "max_length=40," in hdr_block

    # Runtime Pydantic validation check on generated nested model and vm_name Field
    nested_cls_node = next(
        n for n in tree.body if isinstance(n, ast.ClassDef) and n.name.endswith("MetaInput")
    )
    mod_path = tmp_path / "gen_meta.py"
    mod_src = "\n".join(
        [
            "from __future__ import annotations",
            "from pydantic import BaseModel, ConfigDict, Field",
            ast.unparse(nested_cls_node),
            "",
        ]
    )
    mod_path.write_text(mod_src, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("gen_meta_test", mod_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    meta_cls = getattr(mod, nested_cls_node.name)
    assert meta_cls(tag="dev-vm-1").tag == "dev-vm-1"
    with pytest.raises(ValidationError):
        meta_cls(tag="../bad")

    vm_adapter: TypeAdapter[str] = TypeAdapter(
        Annotated[
            str,
            Field(
                min_length=1,
                max_length=64,
                pattern="^[A-Za-z0-9][A-Za-z0-9_-]*$",
            ),
        ]
    )
    assert vm_adapter.validate_python("dev-vm_1") == "dev-vm_1"
    with pytest.raises(ValidationError):
        vm_adapter.validate_python("../bad")

    # Verify sample string generator honors minLength, maxLength, and pattern
    s_min = _sample_str_for_schema({"minLength": 10}, "INC-1")
    assert len(s_min) >= 10
    s_max = _sample_str_for_schema({"maxLength": 3}, "INC-1")
    assert len(s_max) <= 3
    s_lower = _sample_str_for_schema({"pattern": "^[a-z0-9-]+$"}, "INC-1")
    assert re.search("^[a-z0-9-]+$", s_lower) is not None
