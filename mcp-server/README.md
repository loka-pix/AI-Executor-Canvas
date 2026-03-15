# Kai MCP SSE Server

Self-hosted MCP (Model Context Protocol) server with SSE transport.
Pure Python — no Rust, no compilation needed. Works on Termux.

---

## Termux Setup

### 1. Install system packages
```bash
pkg update && pkg upgrade -y
pkg install python nodejs clang lua54 -y
```

### 2. Install Python dependencies (pure Python, no Rust needed)
```bash
pip install starlette uvicorn sympy anyio
```

### 3. Start the server
```bash
python server.py
```

Runs on **http://0.0.0.0:8000** by default.

Custom port:
```bash
python server.py --port 9000
```

---

## Connect Kai

In Kai's MCP settings, set the server URL to:
```
http://localhost:8000/sse
```

From another device on the same Wi-Fi:
```
http://<your-phone-ip>:8000/sse
```

Find your phone's IP:
```bash
ip addr show wlan0
```

---

## Tools

| Tool | What it does |
|------|-------------|
| `execute_code` | Run Python, JavaScript, TypeScript, Lua, C, C++ |
| `test_code` | Run code and compare stdout to expected output |
| `think_deeply` | Structured reasoning scaffold (5 strategies) |
| `solve_math` | Symbolic math: simplify, factor, solve, diff, integrate, limit, series |
| `set_canvas` | Tell the AI which UI it's running in (browser, mobile, terminal…) |
| `get_canvas` | Get current canvas context and render hints |
| `list_canvases` | List all supported canvas types |

---

## Tool Examples

### execute_code
```json
{ "language": "python", "code": "print(sum(range(101)))" }
```

### test_code
```json
{ "language": "lua", "code": "print('hi')", "expected_output": "hi" }
```

### think_deeply
```json
{
  "problem": "Why does quicksort degrade on sorted input?",
  "strategy": "first_principles"
}
```
Strategies: `chain_of_thought`, `devil_advocate`, `first_principles`, `analogical`, `decompose`

### solve_math
```json
{ "expression": "x**2 - 5*x + 6", "operation": "factor" }
```
Operations: `simplify`, `expand`, `factor`, `solve`, `diff`, `integrate`, `limit`, `series`, `evaluate`, `latex_render`

### set_canvas
```json
{ "canvas_type": "mobile" }
```
Canvas types: `browser`, `mobile`, `terminal`, `desktop`, `voice`, `api`

---

## Language Runtime Requirements on Termux

| Language   | Install command |
|------------|----------------|
| Python     | already installed |
| JavaScript | `pkg install nodejs` |
| TypeScript | `npm install -g tsx` |
| Lua        | `pkg install lua54` |
| C / C++    | `pkg install clang` |

---

## Verify server is running

```bash
curl http://localhost:8000/health
```
Should return: `{"status":"ok","server":"kai-mcp-server","tools":[...]}`
