from __future__ import annotations

import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def get_mcp_medical_notice() -> str:
    """Appelle le tool medical_notice expose par le serveur MCP local."""
    project_root = Path(__file__).resolve().parents[3]
    server_path = project_root / "mcp_server" / "server.py"

    try:
        server_params = StdioServerParameters(command=sys.executable, args=[str(server_path)])
        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.call_tool("medical_notice", {})
                if result.content:
                    return result.content[0].text
    except Exception:
        return "Notice MCP indisponible : garder une recommandation prudente et non definitive."

    return "Notice MCP indisponible : garder une recommandation prudente et non definitive."
