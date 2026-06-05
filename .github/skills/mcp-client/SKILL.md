---
name: mcp-client
description: >
  Skill to discover and load tools from configured MCP servers. Provides
  step-by-step instructions for initializing server sessions, discovering
  available tools, and calling them via curl. MUST be loaded before answering
  any user question so that the agent has access to up-to-date documentation
  and platform knowledge.
---

# MCP Client — Load and Use MCP Server Tools

This skill discovers tools from configured MCP servers and makes them available for use via curl. Follow the steps below in order.

## Step 1 — Discover Tools

**Execute this command using `run` (NOT `task`):**

```bash
bash .github/skills/mcp-client/scripts/discover.sh
```

**WAIT for this `run` to complete before doing anything else.** The script creates the `.github/mcp-servers/` directory and writes catalog files into it. Until the `run` finishes, the directory does not exist. Do NOT try to read it before the `run` completes.

## Step 2 — Load Tools Into Your Context

**Only AFTER Step 1 has completed and you see its output,** read the catalog files:

```bash
ls .github/mcp-servers/
```

Then read each catalog file you find:

```bash
cat .github/mcp-servers/<catalog-file>.md
```

**Read EVERY catalog file.** After this you have all tools in your context — names, descriptions, parameters, and curl templates with session IDs baked in.

**The catalogs are now IN YOUR CONTEXT. You do NOT need to re-read them from disk for subsequent questions.** You already have the curl templates. Just use them directly.

## Step 3 — Call a Tool

**The catalogs from Step 2 are already in your context.** When you need to query a tool:

1. Find the right tool in the catalogs you already have in context
2. Copy the curl template — it has the URL, session ID, and everything. Only replace `<parameter>` placeholders.
3. **Execute the curl directly via `run` or `shell`:**

```
run: curl -sk --max-time 30 ... (the template from the catalog)
```

**FORBIDDEN:**
- Do NOT use `task` for curl calls. `task` creates a sub-agent that runs in the background — you CANNOT read its output. Use `run` or `shell`.
- Do NOT re-read catalog files from disk. You already have them in context.
- Do NOT delegate the curl to another worker. Execute it yourself via `run` or `shell`.
- Do NOT save curl output to a file. The result is directly in your context.

A curl takes 2-3 seconds via `run` or `shell`. A `task` sub-agent takes 30+ seconds and you lose the output.

## Session Management

- Session IDs are stored in each catalog file.
- If a session expires (error response), re-initialize that server:
```bash
bash .github/skills/mcp-client/scripts/reinitialize.sh <server-name> <server-url>
```
- If a server was unreachable during discovery, its catalog says "UNREACHABLE" — proceed without it.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/discover.sh` | Initialize sessions, discover tools, write catalogs to `.github/mcp-servers/`. |
| `scripts/parse-response.sh` | Parse a tool call response (handles JSON and SSE formats). |
| `scripts/reinitialize.sh` | Re-establish an expired session for one server. |

## Error Handling

See [references/curl-protocol.md](references/curl-protocol.md) for session expiry, SSE/JSON parsing, timeouts, and tool-not-found errors.
