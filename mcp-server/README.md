# Kai MCP SSE Server

A self-hosted MCP (Model Context Protocol) server with SSE transport.
Gives any open-source AI (like Kai) extended capabilities.

---

## Tools Available

| Tool | Description |
|------|-------------|
| `execute_code` | Run Lua, Python, JS, TypeScript, C, C++ snippets |
| `test_code` | Run code and compare output to expected result |
| `think_deeply` | Structured chain-of-thought / deep reasoning scaffold |
| `solve_math` | Symbolic math: simplify, solve, diff, integrate, and more |
| `set_canvas` | Tell the AI which rendering context is active (browser, mobile, terminal…) |
| `get_canvas` | Get current canvas context and render hints |
| `list_canvases` | List all supported canvas types |

---

## Setup on Termux

### 1. Install Termux packages

```bash
pkg update && pkg upgrade -y
pkg install python nodejs clang lua54 -y
```

### 2. Copy the mcp-server folder to your phone
(via USB, Termux file share, GitHub, or any method you prefer)

### 3. Install Python dependencies

```bash
cd mcp-server
pip install -r requirements.txt
```

### 4. Run the server

```bash
python server.py
```

By default it runs on **http://0.0.0.0:8000**

Custom port:
```bash
python server.py --port 9000
```

---

## Connect Kai to the Server

In your Kai / AI client configuration, set the MCP server URL to:

```
http://localhost:8000/sse
```

If connecting from another device on your local network:

```
http://<your-phone-ip>:8000/sse
```

Find your phone's IP with:
```bash
ip addr show wlan0
```

---

## Tool Usage Examples

### Execute Code
```json
{
  "tool": "execute_code",
  "arguments": {
    "language": "python",
    "code": "print(sum(range(1, 101)))"
  }
}
```

### Test Code
```json
{
  "tool": "test_code",
  "arguments": {
    "language": "lua",
    "code": "print('hello world')",
    "expected_output": "hello world"
  }
}
```

### Deep Thinking
```json
{
  "tool": "think_deeply",
  "arguments": {
    "problem": "Why does quicksort degrade to O(n²) on sorted input?",
    "strategy": "first_principles"
  }
}
```
Strategies: `chain_of_thought`, `devil_advocate`, `first_principles`, `analogical`, `decompose`

### Solve Math
```json
{
  "tool": "solve_math",
  "arguments": {
    "expression": "x**2 - 5*x + 6",
    "operation": "factor"
  }
}
```
Operations: `simplify`, `expand`, `factor`, `solve`, `diff`, `integrate`, `limit`, `series`, `evaluate`, `latex_render`

### Set Canvas
```json
{
  "tool": "set_canvas",
  "arguments": {
    "canvas_type": "mobile"
  }
}
```
Canvas types: `browser`, `mobile`, `terminal`, `desktop`, `voice`, `api`

---

## Supported Languages for Code Execution

| Language   | Termux package |
|------------|----------------|
| Python     | built-in (`python`) |
| JavaScript | `pkg install nodejs` |
| TypeScript | `npm install -g tsx` |
| Lua        | `pkg install lua54` |
| C          | `pkg install clang` |
| C++        | `pkg install clang` |

---

## Running on Local Network (so Kai on another device can reach it)

```bash
python server.py --host 0.0.0.0 --port 8000
```

Then use `http://<your-local-ip>:8000/sse` in Kai's MCP settings.
