from flask import Flask, request, jsonify
import os 
import importlib
import pkgutil 
from dotenv import load_dotenv 
from db import init_db
import tools




# load envs 
load_dotenv()


app = Flask(__name__)


# TOOL REGISTRY

TOOLS = {}


def load_tools(package = tools, prefix="tools"):
    import tools
    for _, module_name, is_pkg  in pkgutil.iter_modules(package.__path__):
        full_module_name = f"{prefix}.{module_name}"
        module = importlib.import_module(full_module_name)
        
        if hasattr(module, "name") and hasattr(module, "handler"):
            TOOLS[module.name] = module
            print(f" loaded tool : {module.name}")
        if is_pkg: 
            sub_pkg = importlib.import_module(full_module_name)
            load_tools(sub_pkg, prefix = full_module_name)

load_tools()
init_db()


# ROUTES
@app.route("/mcp/tools/list", methods=["GET"])
def list_tools():
    tools_info = [
        {
            "name": t.name,
            "description": t.description,
            "input_schema": t.input_schema,
        }
        for t in TOOLS.values()
    ]
    return jsonify({"tools": tools_info})



@app.route("/mcp/tools/call" , methods=["POST"])
def call_tool():
    data = request.get_json() or {}
    tool_name = data.get("name")
    args = data.get("arguments", {})
    
    if not tool_name or tool_name not in TOOLS:
        return jsonify({"error" : "Tool not found"}) , 404
    
    
    auth_header  = request.headers.get("Authorization")
    if auth_header and "Bearer" in auth_header:
        args["token"] = auth_header.split("Bearer ")[1]
    
    
    try: 
        result = TOOLS[tool_name].handler(args)
        return jsonify({"result": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
@app.route("/")
def index():
    return jsonify({"message": "Welcome to the Chainforge MCP Server"})


# MAIN

if __name__ == "__main__": 
    port = int(os.getenv("PORT" , 8000))
    app.run(host="0.0.0.0", port=port, debug=True)
    
