from mcp.server.fastmcp import FastMCP


mcp = FastMCP("medical-tools")


@mcp.tool()
def medical_notice():
    """Retourne la mention de prudence utilisee par le rapport final."""
    return (
        "Outil MCP : les informations fournies servent uniquement à une orientation "
        "clinique préliminaire et doivent être validées par un professionnel de santé."
    )


if __name__ == "__main__":
    mcp.run()
