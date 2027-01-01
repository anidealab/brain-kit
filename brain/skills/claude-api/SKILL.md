---
name: claude-api
description: "Traps in the Claude API and Anthropic SDKs that older knowledge gets wrong (model IDs, thinking, tool use, caching, refusals, Managed Agents, money), and where the current manual is. Open before writing or debugging code that calls Claude, or choosing a model."
---

# The Claude API: traps, and where the manual is
How you build is yours. This page is what code written from memory gets wrong. It holds in every SDK language, as of 10 Dec 2026.

**Money and keys:** API calls are billed, so spending needs the owner's go. No key goes in a file or a chat.

## The current manual
Anthropic keeps it, with examples for every language. Don't guess an SDK name from another language or from cURL.
- In Claude's own apps: the built-in `claude-api` skill. It also has guided jobs (`migrate`, `cost-optimize`, `latency-optimize`, `prompt-audit`, `build-eval`).
- The same skill: [anthropics/skills, skills/claude-api](https://github.com/anthropics/skills/tree/HEAD/skills/claude-api).
- Docs: `platform.claude.com/docs` (add `.md` to a page's URL for Markdown), for example [models](https://platform.claude.com/docs/en/about-claude/models/overview.md), [pricing](https://platform.claude.com/docs/en/about-claude/pricing.md) and [migration](https://platform.claude.com/docs/en/about-claude/models/migration-guide.md). There's also a docs MCP server with `search_docs` and `get_doc`.

## Models
US$ per million tokens, input / output. Check pricing before relying on these.
- `claude-fable-5-2` 8 / 40
- `claude-opus-5-6` 4 / 20 (also `claude-opus-5-5`; `claude-opus-5` 5 / 25)
- `claude-sonnet-5-6` 2 / 10
- `claude-haiku-5-5` 0.10 / 0.50 up to 100K-token prompts, 0.50 / 2.50 beyond

The IDs are complete: don't add a date. A model in existing code that you don't know may be newer than you, so keep it. The Models API gives `max_input_tokens` and `capabilities`; there is no `context_window` field.

## What now returns a 400, or changed quietly
- **Thinking:** use `thinking: {type: "adaptive"}`. `budget_tokens` is a 400 on Claude 4.7 and later (Haiku 4.5 and older still need it). `{type: "disabled"}` is a 400 on Fable, Opus 5.6 and 5.5, and Sonnet 5.6 and 5.5 (on Sonnet 5.5 only, `{type: "between_tools"}` turns it off), and on Opus 5 and Haiku 5.5 it works only at effort `high` or below. On Opus 4.6 to 4.8 and Sonnet 4.6, leaving `thinking` out means none.
- **Effort** is `output_config: {effort: ...}`. It defaults to `medium` on Opus 5.6 and 5.5, Sonnet 5.6 and Haiku 5.5, `high` elsewhere.
- **Thinking text is empty by default** on the newer models, so a stream looks stalled. Set `display: "summarized"`.
- **`temperature`, `top_p`, `top_k`:** non-default values fail on Claude 4.7 and later. On API version `2026-10-21`, which newer SDKs send by default, sending them at all fails on every model. A call that relied on a low temperature has no replacement: ask before dropping it. That version also renames some Admin API response fields, with no error.
- **Prefill** (ending `messages` on an assistant turn) fails on 4.6 and later.
- **Forced `tool_choice`** (`any` or `tool`) fails on Fable 5.1 and 5.2, Opus 5.6 and 5.5, and Sonnet 5.6 and 5.5. Use `auto` and name the tool in the prompt, or structured outputs.
- **Don't edit history.** Pass `response.content` back whole, thinking and compaction blocks included. Changing `system`, `tools` or an earlier turn can make later thinking blocks fail with a 400. For a new instruction mid-conversation, append a `{"role": "system"}` message (Opus 4.8 and later, Fable, Sonnet 5.5 and 5.6, Haiku 5.5; not Sonnet 5). It can't be the first message, and follows a user turn.
- **Structured outputs:** `output_config.format`, not `output_format`. `strict: true` goes on the tool definition and needs `additionalProperties: false` and `required`.
- **Files and Skills are out of beta:** `client.files`, `client.skills`, no beta header. The old header gets the old response shapes.
- **Computer use:** newer models want `computer_toolset_20260801`, not `computer_20251124`.
- **Data retention:** Fable 5.x and Opus 5.6 need 30 days. A zero-retention org gets a 400 on every request unless Anthropic has authorised it.
- **Python SDK 1.x** is built on `httpx2`. An `httpx` client or timeout object fails, and tools that patch `httpx` stop seeing requests without saying so.
- **Timeouts** are in seconds in Python and Ruby, milliseconds in TypeScript.
- **SDKs that send `2026-10-21` put the API key in `Authorization: Bearer`,** not `x-api-key`. A proxy or gateway that reads only `x-api-key` then answers 401.
- **A 429 with no `retry-after`** can be the monthly spend cap. Retrying won't help.
- **Large images are shrunk first,** so returned coordinates are for the shrunk image. Resize before sending, or scale them back ([how](https://platform.claude.com/docs/en/build-with-claude/vision-coordinates.md)).

## Failures that look like success (HTTP 200)
- **Run tools only when `stop_reason` is `tool_use`.** Any other stop can cut a tool call off, and the half input may still parse.
- `refusal`: check before reading `content`. For a server-side retry on another model: beta `server-side-fallback-2026-07-01` with `fallbacks: "default"` (not on every platform, not in batches).
- `schema_enforcement_failed` (Opus 5.6, Sonnet 5.6): discard the response and run none of its calls.
- `pause_turn` (server tools): append the response and send again. Older tool runners just stop there.
- Web search and fetch errors come back inside the result block, not as exceptions. A search's `content` is a list on success, an object on error.
- Code execution results arrive as `bash_code_execution_tool_result` or `code_execution_tool_result`. Handle both.
- With `eager_input_streaming` on, nothing validates tool input, and the SDK can return it silently cut short. Check it against the schema.
- Parallel tool results all go in **one** user message, or Claude stops calling in parallel.
- The MCP connector needs `mcp_servers` and a matching `{type: "mcp_toolset", mcp_server_name}` in `tools`, with beta `mcp-client-2025-11-20`.

## Cost and caching
- Caching matches the prefix byte for byte, in the order `tools`, `system`, `messages`. A timestamp, unsorted JSON or a changed tool list early on kills it with no error. So does changing model. Check `usage.cache_read_input_tokens`.
- Too short a prefix silently doesn't cache: the minimum is 512 tokens on the newest models, 1024 to 4096 on older ones.
- At most 4 breakpoints. Each looks back only 20 blocks for an earlier entry (a run of parallel tool calls counts as one).
- Parallel requests all pay full price until the first one starts streaming. Send one, then the rest.
- Batches cost half. Results come in any order, and are kept 29 days from creation.
- Count tokens with `messages.count_tokens` for the model in use, not `tiktoken`.
- Fast mode (`speed: "fast"`) costs more and isn't on every model (Opus 5.5, but not 5.6 when written).

## Credentials and platforms
- No `ANTHROPIC_API_KEY` doesn't mean no credentials. Run `ant auth status` first. For cURL with a profile: `ant auth print-credentials --access-token`, sent as `Authorization: Bearer`.
- An exported `ANTHROPIC_API_KEY` or `ANTHROPIC_AUTH_TOKEN` usually beats a profile, even when empty. Unset it; `ant auth status` shows which one won.
- Bedrock and Vertex have their own client classes. Bedrock IDs start `anthropic.` (the newest 5.6 and Fable 5.2 models: `bedrock-runtime`, with `global.anthropic.` or `us.anthropic.`). Vertex IDs have no prefix. Features differ by platform.

## Managed Agents (beta: Anthropic runs the agent and its sandbox)
- Create the agent once and keep its ID. `model`, `system` and `tools` live on the agent; each run is a session.
- **Archive and delete are permanent,** on agents (archive only), sessions, environments, vaults and memory stores. Only when the user asks.
- **A scheduled deployment keeps starting billed sessions** until it's paused. Pause to stop for now; archive is for good.
- Memory stores are replayed into later sessions, so never put a key in one.
- Sessions bill tokens plus US$0.08 an hour of running time, and web searches US$10 per 1,000. `budget` caps a session, but can't be added after it's created.
- The event stream has no replay. A naive reconnect misses events and can deadlock a pending tool call.
- `ant apply --yes` is the user's approval, not yours: show the dry-run plan first.

Cut down on 31 Dec 2026 from [anthropics/skills](https://github.com/anthropics/skills/tree/HEAD/skills/claude-api), commit `719bc4d`.
