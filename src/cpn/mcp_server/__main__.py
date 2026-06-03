"""Entry point: run the Career Pivot Navigator MCP server over stdio.

uv run cpn-mcp
# or
uv run python -m cpn.mcp_server
"""

from __future__ import annotations

from cpn.mcp_server.server import mcp


def main() -> None:
    mcp.run()  # stdio transport (local hosting)


if __name__ == "__main__":
    main()
