"""
MCP Self-Hosted Server with SSE Transport
==========================================
Gives any open-source AI (e.g. Kai) the following capabilities:
  - execute_code       : Run Lua, Python, JS, TS, C, C++ snippets
  - test_code          : Run code and compare output to expected
  - think_deeply       : Structured deep-thinking / chain-of-thought
  - solve_math         : Symbolic mathematics (simplify, solve, diff, integrate, etc.)
  - set_canvas         : Tell the AI which rendering environment is active
  - get_canvas         : Get current canvas context and render hints
  - list_canvases      : List all supported canvas types

Run locally:
  python server.py

Then connect your AI to:
  http://localhost:8000/sse
"""

import json
import asyncio
from typing import Any

from mcp.server import Server
from mcp.server.sse import SseServerTransport
from mcp.types import (
    Tool,
    TextContent,
    CallToolResult,
    ListToolsResult,
)
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.requests import Request
from starlette.responses import Response
import uvicorn

from tools.executor import execute_code, test_code
from tools.thinking import think_deeply, get_thought_history
from tools.math_tools import solve_math
from tools.canvas import set_canvas, get_canvas, list_canvases

# ---------------------------------------------------------------------------
# MCP Server setup
# ---------------------------------------------------------------------------

mcp = Server("kai-mcp-server")


# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------

TOOLS: list[Tool] = [
    Tool(
        name="execute_code",
        description=(
            "Execute a code snippet in the specified language and return stdout, stderr, and exit code. "
            "Supported languages: python, javascript, typescript, lua, c, cpp"
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "language": {
                    "type": "string",
                    "description": "Programming language: python, javascript, typescript, lua, c, cpp",
                },
                "code": {
                    "type": "string",
                    "description": "The source code to execute.",
                },
            },
            "required": ["language", "code"],
        },
    ),
    Tool(
        name="test_code",
        description=(
            "Execute code and compare its stdout to an expected output string. "
            "Returns whether the test passed, plus full output details."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "language": {"type": "string", "description": "Programming language"},
                "code": {"type": "string", "description": "The source code to test"},
                "expected_output": {
                    "type": "string",
                    "description": "The exact expected stdout (will be trimmed for comparison)",
                },
            },
            "required": ["language", "code", "expected_output"],
        },
    ),
    Tool(
        name="think_deeply",
        description=(
            "Generate a structured reasoning scaffold for a complex problem. "
            "Choose a strategy to guide the thinking process. "
            "Strategies: chain_of_thought | devil_advocate | first_principles | analogical | decompose"
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "problem": {
                    "type": "string",
                    "description": "The problem or question to reason through.",
                },
                "strategy": {
                    "type": "string",
                    "description": "Reasoning strategy: chain_of_thought (default), devil_advocate, first_principles, analogical, decompose",
                    "default": "chain_of_thought",
                },
                "hints": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of known facts or constraints to incorporate.",
                },
            },
            "required": ["problem"],
        },
    ),
    Tool(
        name="solve_math",
        description=(
            "Perform symbolic mathematics on an expression. "
            "Operations: simplify | expand | factor | solve | diff | integrate | limit | series | evaluate | latex_render. "
            "For limit, use format 'expr, point' e.g. 'sin(x)/x, 0'. "
            "For series, use 'expr, point, order' e.g. 'exp(x), 0, 5'."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression, e.g. 'x**2 - 4', 'sin(x)/x, 0'",
                },
                "operation": {
                    "type": "string",
                    "description": "Operation to perform: simplify, expand, factor, solve, diff, integrate, limit, series, evaluate, latex_render",
                    "default": "simplify",
                },
                "variable": {
                    "type": "string",
                    "description": "The symbolic variable to use (default: x)",
                    "default": "x",
                },
            },
            "required": ["expression"],
        },
    ),
    Tool(
        name="set_canvas",
        description=(
            "Switch the active rendering canvas so the AI adapts its output format appropriately. "
            "Canvases: browser | mobile | terminal | desktop | voice | api"
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "canvas_type": {
                    "type": "string",
                    "description": "Canvas type: browser, mobile, terminal, desktop, voice, api",
                },
                "metadata": {
                    "type": "object",
                    "description": "Optional extra context about the canvas (e.g. screen size, OS).",
                },
            },
            "required": ["canvas_type"],
        },
    ),
    Tool(
        name="get_canvas",
        description="Get the current active canvas context, its capabilities, and render hints.",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
    Tool(
        name="list_canvases",
        description="List all supported canvas types with their capabilities.",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
]


# ---------------------------------------------------------------------------
# Tool handlers
# ---------------------------------------------------------------------------

@mcp.list_tools()
async def list_tools() -> list[Tool]:
    return TOOLS


@mcp.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    try:
        if name == "execute_code":
            result = execute_code(arguments["language"], arguments["code"])

        elif name == "test_code":
            result = test_code(
                arguments["language"],
                arguments["code"],
                arguments["expected_output"],
            )

        elif name == "think_deeply":
            result = think_deeply(
                problem=arguments["problem"],
                steps=arguments.get("hints", []),
                strategy=arguments.get("strategy", "chain_of_thought"),
            )

        elif name == "solve_math":
            result = solve_math(
                expression=arguments["expression"],
                operation=arguments.get("operation", "simplify"),
                variable=arguments.get("variable", "x"),
            )

        elif name == "set_canvas":
            result = set_canvas(
                canvas_type=arguments["canvas_type"],
                metadata=arguments.get("metadata"),
            )

        elif name == "get_canvas":
            result = get_canvas()

        elif name == "list_canvases":
            result = list_canvases()

        else:
            result = {"error": f"Unknown tool: {name}"}

        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]

    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}, indent=2))]


# ---------------------------------------------------------------------------
# SSE transport + Starlette app
# ---------------------------------------------------------------------------

sse_transport = SseServerTransport("/messages")


async def handle_sse(request: Request) -> Response:
    async with sse_transport.connect_sse(
        request.scope, request.receive, request._send
    ) as streams:
        await mcp.run(
            streams[0],
            streams[1],
            mcp.create_initialization_options(),
        )
    return Response()


async def handle_messages(request: Request) -> Response:
    await sse_transport.handle_post_message(request.scope, request.receive, request._send)
    return Response()


app = Starlette(
    routes=[
        Route("/sse", endpoint=handle_sse),
        Mount("/messages", app=sse_transport.handle_post_message),
    ]
)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Kai MCP SSE Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="Port to listen on (default: 8000)")
    args = parser.parse_args()

    print(f"Starting MCP SSE Server on http://{args.host}:{args.port}")
    print(f"SSE endpoint: http://{args.host}:{args.port}/sse")
    print(f"Tools available: {[t.name for t in TOOLS]}")
    print()

    uvicorn.run(app, host=args.host, port=args.port)
