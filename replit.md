# Workspace

## Overview

pnpm workspace monorepo using TypeScript. Each package manages its own dependencies.
Also contains a standalone Python MCP SSE server (`mcp-server/`) for use with Termux and open-source AI models like Kai.

## Stack

- **Monorepo tool**: pnpm workspaces
- **Node.js version**: 24
- **Package manager**: pnpm
- **TypeScript version**: 5.9
- **API framework**: Express 5
- **Database**: PostgreSQL + Drizzle ORM
- **Validation**: Zod (`zod/v4`), `drizzle-zod`
- **API codegen**: Orval (from OpenAPI spec)
- **Build**: esbuild (CJS bundle)

## Structure

```text
artifacts-monorepo/
├── artifacts/              # Deployable applications
│   └── api-server/         # Express API server
├── lib/                    # Shared libraries
│   ├── api-spec/           # OpenAPI spec + Orval codegen config
│   ├── api-client-react/   # Generated React Query hooks
│   ├── api-zod/            # Generated Zod schemas from OpenAPI
│   └── db/                 # Drizzle ORM schema + DB connection
├── mcp-server/             # Python MCP SSE Server (for Termux / Kai AI)
│   ├── server.py           # Main MCP server with SSE transport
│   ├── requirements.txt    # Python dependencies
│   ├── README.md           # Termux setup instructions
│   └── tools/
│       ├── executor.py     # Code execution (Python, JS, TS, Lua, C, C++)
│       ├── thinking.py     # Deep thinking / chain-of-thought scaffolds
│       ├── math_tools.py   # Symbolic mathematics via sympy
│       └── canvas.py       # Multi-canvas context awareness
├── scripts/                # Utility scripts (single workspace package)
├── pnpm-workspace.yaml     # pnpm workspace
├── tsconfig.base.json      # Shared TS options
├── tsconfig.json           # Root TS project references
└── package.json            # Root package with hoisted devDeps
```

## MCP Server (mcp-server/)

Self-hosted MCP server with SSE transport, written in Python for Termux compatibility.

### Tools
- `execute_code` — run Lua, Python, JS, TypeScript, C, C++
- `test_code` — run code and compare output to expected
- `think_deeply` — structured chain-of-thought / reasoning scaffold (5 strategies)
- `solve_math` — symbolic math: simplify, factor, solve, diff, integrate, limit, series
- `set_canvas` / `get_canvas` / `list_canvases` — multi-canvas context awareness

### Run on Termux
```bash
pkg install python nodejs clang lua54 -y
pip install -r requirements.txt
python server.py
```

SSE endpoint: `http://localhost:8000/sse`

## TypeScript & Composite Projects

Every package extends `tsconfig.base.json` which sets `composite: true`. The root `tsconfig.json` lists all packages as project references. This means:

- **Always typecheck from the root** — run `pnpm run typecheck`
- **`emitDeclarationOnly`** — we only emit `.d.ts` files during typecheck
- **Project references** — when package A depends on package B, A's `tsconfig.json` must list B in its `references` array

## Root Scripts

- `pnpm run build` — runs `typecheck` first, then recursively runs `build` in all packages that define it
- `pnpm run typecheck` — runs `tsc --build --emitDeclarationOnly` using project references

## Packages

### `artifacts/api-server` (`@workspace/api-server`)

Express 5 API server. Routes live in `src/routes/` and use `@workspace/api-zod` for request and response validation and `@workspace/db` for persistence.

### `lib/db` (`@workspace/db`)

Database layer using Drizzle ORM with PostgreSQL. Exports a Drizzle client instance and schema models.

### `lib/api-spec` (`@workspace/api-spec`)

Owns the OpenAPI 3.1 spec (`openapi.yaml`) and the Orval config (`orval.config.ts`).
Run codegen: `pnpm --filter @workspace/api-spec run codegen`

### `lib/api-zod` (`@workspace/api-zod`)

Generated Zod schemas from the OpenAPI spec.

### `lib/api-client-react` (`@workspace/api-client-react`)

Generated React Query hooks and fetch client from the OpenAPI spec.

### `scripts` (`@workspace/scripts`)

Utility scripts package. Each script is a `.ts` file in `src/` with a corresponding npm script in `package.json`.
