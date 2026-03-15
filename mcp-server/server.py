"""
MCP Self-Hosted Server with SSE Transport
==========================================
Pure Python — no Rust, no pydantic, no compilation needed.
Implements MCP protocol (JSON-RPC 2.0 over SSE) manually.

Dependencies (all pure Python, install without Rust):
  pip install starlette uvicorn sympy anyio

Run:
  python server.py [--host 0.0.0.0] [--port 8000]

Connect your AI to:
  http://localhost:8000/sse
"""

import json
import uuid
import asyncio
import argparse
from typing import Any

from starlette.applications import Starlette
from starlette.routing import Route
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
from starlette.background import BackgroundTask
import uvicorn

from tools.executor import execute_code, test_code
from tools.thinking import think_deeply
from tools.math_tools import solve_math
from tools.canvas import set_canvas, get_canvas, list_canvases

# ---------------------------------------------------------------------------
# Session management — each SSE connection gets its own queue
# ---------------------------------------------------------------------------

_sessions: dict[str, asyncio.Queue] = {}

# ---------------------------------------------------------------------------
# Tool registry
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "execute_code",
        "description": (
            "Execute a code snippet and return stdout, stderr, and exit code. "
            "Supported languages: python, javascript, typescript, lua, c, cpp"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "language": {"type": "string", "description": "python | javascript | typescript | lua | c | cpp"},
                "code": {"type": "string", "description": "Source code to run"},
            },
            "required": ["language", "code"],
        },
    },
    {
        "name": "test_code",
        "description": "Run code and compare its stdout to an expected output string. Returns pass/fail.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "language": {"type": "string"},
                "code": {"type": "string"},
                "expected_output": {"type": "string", "description": "Expected stdout (trimmed for comparison)"},
            },
            "required": ["language", "code", "expected_output"],
        },
    },
    {
        "name": "think_deeply",
        "description": (
            "Generate a structured reasoning scaffold for a complex problem. "
            "Strategies: chain_of_thought | devil_advocate | first_principles | analogical | decompose"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "problem": {"type": "string", "description": "The problem to reason through"},
                "strategy": {
                    "type": "string",
                    "description": "chain_of_thought (default) | devil_advocate | first_principles | analogical | decompose",
                    "default": "chain_of_thought",
                },
                "hints": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional known facts or constraints",
                },
            },
            "required": ["problem"],
        },
    },
    {
        "name": "solve_math",
        "description": (
            "Symbolic mathematics. Operations: simplify | expand | factor | solve | diff | integrate | "
            "limit | series | evaluate | latex_render. "
            "For limit: 'expr, point' e.g. 'sin(x)/x, 0'. "
            "For series: 'expr, point, order' e.g. 'exp(x), 0, 5'."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "Math expression, e.g. 'x**2 - 4'"},
                "operation": {
                    "type": "string",
                    "description": "simplify | expand | factor | solve | diff | integrate | limit | series | evaluate | latex_render",
                    "default": "simplify",
                },
                "variable": {"type": "string", "description": "Symbolic variable (default: x)", "default": "x"},
            },
            "required": ["expression"],
        },
    },
    {
        "name": "set_canvas",
        "description": (
            "Switch the active rendering canvas so the AI adapts its output format. "
            "Types: browser | mobile | terminal | desktop | voice | api"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "canvas_type": {"type": "string", "description": "browser | mobile | terminal | desktop | voice | api"},
                "metadata": {"type": "object", "description": "Optional extra context (screen size, OS, etc.)"},
            },
            "required": ["canvas_type"],
        },
    },
    {
        "name": "get_canvas",
        "description": "Get the current active canvas context and its render hints.",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "list_canvases",
        "description": "List all supported canvas types with their capabilities.",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
]

# ---------------------------------------------------------------------------
# Tool dispatcher
# ---------------------------------------------------------------------------

def dispatch_tool(name: str, arguments: dict) -> Any:
    if name == "execute_code":
        return execute_code(arguments["language"], arguments["code"])
    if name == "test_code":
        return test_code(arguments["language"], arguments["code"], arguments["expected_output"])
    if name == "think_deeply":
        return think_deeply(
            problem=arguments["problem"],
            steps=arguments.get("hints", []),
            strategy=arguments.get("strategy", "chain_of_thought"),
        )
    if name == "solve_math":
        return solve_math(
            expression=arguments["expression"],
            operation=arguments.get("operation", "simplify"),
            variable=arguments.get("variable", "x"),
        )
    if name == "set_canvas":
        return set_canvas(arguments["canvas_type"], arguments.get("metadata"))
    if name == "get_canvas":
        return get_canvas()
    if name == "list_canvases":
        return list_canvases()
    return {"error": f"Unknown tool: {name}"}

# ---------------------------------------------------------------------------
# JSON-RPC handler
# ---------------------------------------------------------------------------

def handle_jsonrpc(body: dict, session_id: str) -> dict | None:
    """
    Process a JSON-RPC 2.0 request and return a response dict (or None for notifications).
    """
    rpc_id = body.get("id")
    method = body.get("method", "")
    params = body.get("params", {})

    def ok(result):
        return {"jsonrpc": "2.0", "id": rpc_id, "result": result}

    def err(code, message):
        return {"jsonrpc": "2.0", "id": rpc_id, "error": {"code": code, "message": message}}

    try:
        if method == "initialize":
            return ok({
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "kai-mcp-server", "version": "1.0.0"},
            })

        if method == "notifications/initialized":
            return None  # no response for notifications

        if method == "ping":
            return ok({})

        if method == "tools/list":
            return ok({"tools": TOOLS})

        if method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            if not tool_name:
                return err(-32602, "Missing tool name")
            result = dispatch_tool(tool_name, arguments)
            return ok({
                "content": [
                    {"type": "text", "text": json.dumps(result, indent=2, default=str)}
                ],
                "isError": False,
            })

        # Unknown method
        if rpc_id is not None:
            return err(-32601, f"Method not found: {method}")
        return None

    except Exception as e:
        if rpc_id is not None:
            return err(-32603, str(e))
        return None

# ---------------------------------------------------------------------------
# SSE endpoint
# ---------------------------------------------------------------------------

async def sse_endpoint(request: Request) -> Response:
    session_id = str(uuid.uuid4())
    queue: asyncio.Queue = asyncio.Queue()
    _sessions[session_id] = queue

    async def event_stream():
        # Tell the client which URL to POST messages to
        yield f"event: endpoint\ndata: /messages?sessionId={session_id}\n\n"
        try:
            while True:
                try:
                    msg = await asyncio.wait_for(queue.get(), timeout=30.0)
                    if msg is None:
                        break
                    yield f"event: message\ndata: {json.dumps(msg)}\n\n"
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
        finally:
            _sessions.pop(session_id, None)

    async def stream_generator():
        async for chunk in event_stream():
            yield chunk.encode("utf-8")

    return Response(
        content=stream_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

# ---------------------------------------------------------------------------
# Messages endpoint (client POSTs JSON-RPC here)
# ---------------------------------------------------------------------------

async def messages_endpoint(request: Request) -> JSONResponse:
    session_id = request.query_params.get("sessionId")
    queue = _sessions.get(session_id)
    if queue is None:
        return JSONResponse({"error": "Unknown session"}, status_code=404)

    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    response = handle_jsonrpc(body, session_id)
    if response is not None:
        await queue.put(response)

    return JSONResponse({"ok": True})

# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

async def health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "server": "kai-mcp-server", "tools": [t["name"] for t in TOOLS]})

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = Starlette(
    routes=[
        Route("/sse", endpoint=sse_endpoint),
        Route("/messages", endpoint=messages_endpoint, methods=["POST"]),
        Route("/health", endpoint=health),
    ]
)

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Kai MCP SSE Server")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    print(f"Starting Kai MCP SSE Server")
    print(f"SSE endpoint : http://{args.host}:{args.port}/sse")
    print(f"Health check : http://{args.host}:{args.port}/health")
    print(f"Tools        : {[t['name'] for t in TOOLS]}")
    print()

    uvicorn.run(app, host=args.host, port=args.port)
