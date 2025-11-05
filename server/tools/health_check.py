name = "health_check"
description = "Check if the MCP server is running."
input_schema = {"type": "object",  "properties": {}}


def handler(args):
    return {
        "content": [{"type": "text",  "text": "server is healthy"}],
        "is_error" : False
    }
