---
name: mcp-builder
description: "Building an MCP server: the TypeScript SDK's v2 and its traps (training data mostly shows v1), where the current TypeScript and Python docs are, tool and transport facts, and a script that tests whether a model can use the server. Open before writing or testing one."
---

# Building an MCP server
A server that gives models tools for a service. The design is yours.

## Current docs
- Spec: `https://modelcontextprotocol.io/sitemap.xml`, then add `.md` to a page's address.
- TypeScript v2: `https://ts.sdk.modelcontextprotocol.io/v2/llms.txt` (every page also as `.md`), and `https://raw.githubusercontent.com/modelcontextprotocol/typescript-sdk/main/README.md`. Runnable examples: `https://github.com/modelcontextprotocol/typescript-sdk/tree/main/examples`.
- TypeScript v1: `https://raw.githubusercontent.com/modelcontextprotocol/typescript-sdk/v1.x/README.md`.
- Python (FastMCP): `https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md`.

## TypeScript: which SDK
- **v2** (`@modelcontextprotocol/server`) is the current stable one, for new servers. **v1** (`@modelcontextprotocol/sdk`) gets only bug and security fixes: keep it where a project already uses it. Don't mix them. To move: `npx @modelcontextprotocol/codemod@latest v1-to-v2 .`, then `grep -rn '@mcp-codemod-error' .`
- Packages: `@modelcontextprotocol/server` and `zod`; for HTTP `@modelcontextprotocol/express`, `@modelcontextprotocol/node`, `express`; `@modelcontextprotocol/client` to test. Node 20+.

## v2 traps
- Imports: `McpServer` from `@modelcontextprotocol/server`, `serveStdio` from `@modelcontextprotocol/server/stdio`, `import * as z from "zod/v4"`.
- `zod` must be `^4.2.0`. 4.0 to 4.1 fails type-checking, and under `tsx` it runs with a warning and (before 4.1.13) drops `.describe()` text.
- `inputSchema: z.object({...})`, not a bare shape. Register with `registerTool`, `registerResource`, `registerPrompt`; `server.tool()` is gone.
- Entry points take a factory: `serveStdio(createServer)`, `createMcpHandler(createServer)`. Over HTTP it's called **per request** and must return a new `McpServer` each time. A shared one passes one-at-a-time tests, then concurrent requests fail with `-32603`, the cause only in the handler's `onerror`. Make API clients and caches at module scope.
- A declared `outputSchema` turns any successful result without matching `structuredContent` into an error, and it disallows extra fields. Declare it only where output is always JSON.
- Anything thrown in a tool handler becomes an `isError: true` result with the error's message, which the model reads. Resource and prompt callbacks have no such channel: throw `ProtocolError`.
- Handler context: `ctx.mcpReq.signal`, `ctx.http?.authInfo`. `McpError` is now `ProtocolError`.
- **HTTP has no authentication of its own.** Beyond localhost, put `requireBearerAuth({ verifier, requiredScopes, expectedResource })` (from `@modelcontextprotocol/express`) before the route. The verifier must return `expiresAt`, or the token is rejected; `expectedResource` refuses tokens meant for another service.
- `createMcpExpressApp()` checks `Host` and `Origin` on localhost binds (DNS rebinding). Binding `0.0.0.0`, name the hosts: `createMcpExpressApp({ host: "0.0.0.0", allowedHosts: ["mcp.example.com"] })`.
- Under `createMcpHandler`, announce changes with `handler.notify.toolsChanged()`.
- A test client's `StdioClientTransport` passes the child only a safe default environment: give keys in `env: { ...getDefaultEnvironment(), KEY }`.

## Either language
- On stdio, one `console.log` or `print` to stdout corrupts the protocol. Log to stderr.
- SSE is deprecated: Streamable HTTP for remote, stdio for local.
- Annotation defaults are the cautious ones: `readOnlyHint` false, `destructiveHint` true, `idempotentHint` false, `openWorldHint` true. They're hints, not security.
- Prefix tool names with the service (`slack_send_message`), since other servers sit beside yours. The description is all the model has to choose by.
- Cap a response (25,000 characters is a good default) by returning fewer items with a `next_offset`, not by cutting text.
- Inspect by hand: `npx @modelcontextprotocol/inspector node dist/index.js`.
- Keys come from environment variables, never a file or the chat.

## Can a model use it?
`scripts/evaluation.py` has a model answer questions using only your server's tools, and reports accuracy, tool calls and the model's feedback on the tools. It calls the Anthropic API (`ANTHROPIC_API_KEY`, billed: the owner's go).

```bash
pip install -r scripts/requirements.txt
python scripts/evaluation.py -t stdio -c python -a server.py -m <current model id> -o report.md evaluation.xml
```
- Pass `-m`: its default is an old model (`claude-3-7-sonnet-20250219`).
- `-e KEY=value` for a stdio server's variables. For `-t http` or `-t sse`, start the server yourself and give `-u <url>`, `-H "Authorization: Bearer ..."`.
- Questions (format as in `scripts/example_evaluation.xml`): `<evaluation><qa_pair><question>..</question><answer>..</answer></qa_pair></evaluation>`. What makes them useful: read-only, independent, needing many calls, not solvable by one keyword search, and one answer that stays true over time, since it's compared as a string. Solve each yourself first.

Cut down on 31 Dec 2026 from Anthropic's mcp-builder.
