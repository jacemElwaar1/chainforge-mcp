import os, json
from openai import OpenAI
from dotenv import load_dotenv
from rich.console import Console
from client.mcp_client import MCPClient

load_dotenv()
console = Console()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
mcp = MCPClient("http://127.0.0.1:8000")

# Load tools
tools = mcp.list_tools()
console.print(f"[bold cyan]Connected to MCP server![/bold cyan]")
console.print(f"Available tools: {[t['name'] for t in tools]}")

# Prepare a simple context of available tools for the model
tools_context = "\n".join([f"- {t['name']}: {t['description']}" for t in tools])

def ai_decide_tool(query):
    """Ask the AI which tool to use and with what arguments."""
    system = f"""You are a backend assistant that can call tools from an MCP server.
Each tool has a name and a description.

Available tools:
{tools_context}

When the user gives a request, respond ONLY with valid JSON:
{{"tool": "<tool_name>", "arguments": {{...}}}}"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": query}
        ],
        temperature=0
    )

    try:
        data = json.loads(response.choices[0].message.content)
        return data
    except Exception:
        console.print("[red]⚠️ AI returned invalid JSON.[/red]")
        console.print(response.choices[0].message.content)
        return None


def run_agent():
    console.print("\n[bold yellow]🤖 MCP Agent Ready![/bold yellow]")
    while True:
        query = input("\nAsk me something (or 'exit'): ").strip()
        if query.lower() in ("exit", "quit"):
            break

        plan = ai_decide_tool(query)
        if not plan:
            continue

        tool_name = plan.get("tool")
        args = plan.get("arguments", {})

        console.print(f"[cyan]→ Using tool:[/cyan] {tool_name}")
        result = mcp.call_tool(tool_name, args)
        console.print_json(result)


if __name__ == "__main__":
    run_agent()
