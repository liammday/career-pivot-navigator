"""The MCP server registers the occupation tool with a sound schema (no network)."""

import pytest

from cpn.mcp_server.server import mcp

pytestmark = pytest.mark.asyncio


async def test_tools_are_registered():
    names = {t.name for t in await mcp.list_tools()}
    assert {
        "cpn_get_occupation_lmi",
        "cpn_translate_military_role",
        "cpn_rank_occupations",
        "cpn_render_plan",
    } <= names


async def test_tool_input_requires_query():
    tool = next(t for t in await mcp.list_tools() if t.name == "cpn_get_occupation_lmi")
    schema = tool.inputSchema
    occupation_query = schema["$defs"]["OccupationQuery"]
    assert "query" in occupation_query["properties"]
    assert "query" in occupation_query["required"]


async def test_tool_marked_read_only():
    tool = next(t for t in await mcp.list_tools() if t.name == "cpn_get_occupation_lmi")
    assert tool.annotations.readOnlyHint is True
