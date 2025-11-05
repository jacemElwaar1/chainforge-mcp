import requests

class MCPClient:
    """HTTP client to interact with your Flask MCP server."""

    def __init__(self, base_url="http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")

    def list_tools(self):
        res = requests.get(f"{self.base_url}/mcp/tools/list")
        res.raise_for_status()
        return res.json()["tools"]

    def call_tool(self, name, arguments=None):
        res = requests.post(
            f"{self.base_url}/mcp/tools/call",
            json={"name": name, "arguments": arguments or {}}
        )
        res.raise_for_status()
        return res.json()["result"]
