# MCP Client — Curl Protocol Reference

## Protocol: MCP over Streamable HTTP

All configured MCP servers use **Streamable HTTP** transport (MCP specification 2024-11-05). Communication is via `POST` to the server's URL endpoint. Responses may be JSON or Server-Sent Events (SSE).

## Session Lifecycle

Every server requires a session before tool calls. The session is established once and reused.

### Initialize

```bash
HEADER_FILE=$(mktemp)
curl -sk --connect-timeout 10 --max-time 15 \
  --post301 --post302 --post303 \
  -X POST "$SERVER_URL" \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -D "$HEADER_FILE" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"copilot-agent","version":"1.0"}}}' \
  2>/dev/null > /dev/null

SESSION_ID=$(grep -i 'mcp-session-id' "$HEADER_FILE" | head -1 | cut -d: -f2 | tr -d ' \r\n')
rm -f "$HEADER_FILE"
```

### Notify Initialized

```bash
curl -sk --max-time 10 \
  --post301 --post302 --post303 \
  -X POST "$SERVER_URL" \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Mcp-Session-Id: $SESSION_ID" \
  -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'
```

### Discover Tools

```bash
curl -sk --max-time 30 --post301 --post302 --post303 \
  -X POST "$SERVER_URL" \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Mcp-Session-Id: $SESSION_ID" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
```

Returns a JSON-RPC result with `tools` array. Each tool has `name`, `description`, and `inputSchema` (JSON Schema for parameters).

### Call a Tool

```bash
curl -sk --max-time 30 --post301 --post302 --post303 \
  -X POST "$SERVER_URL" \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Mcp-Session-Id: $SESSION_ID" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"<tool_name>","arguments":{<tool_arguments>}}}'
```

## Response Parsing

### JSON Response (`Content-Type: application/json`)

```bash
RESPONSE=$(curl -sk ... )
echo "$RESPONSE" | python3 -c "
import sys, json
data = json.load(sys.stdin)
if 'result' in data:
    for content in data['result'].get('content', []):
        if content.get('type') == 'text':
            print(content['text'])
elif 'error' in data:
    print(f'ERROR: {data[\"error\"][\"message\"]}', file=sys.stderr)
"
```

### SSE Response (`Content-Type: text/event-stream`)

SSE responses have lines starting with `data: ` followed by JSON-RPC messages:

```bash
RESPONSE=$(curl -sk ... )
echo "$RESPONSE" | python3 -c "
import sys, json
for line in sys.stdin:
    line = line.strip()
    if line.startswith('data: '):
        line = line[6:]
    if not line: continue
    try:
        data = json.loads(line)
        if 'result' in data:
            for c in data['result'].get('content', []):
                if c.get('type') == 'text': print(c['text'])
    except json.JSONDecodeError: pass
"
```

### Universal Parser Script (handles both JSON and SSE)

Use the parser script — it handles both formats automatically:

```bash
RESPONSE=$(curl -sk ... )
echo "$RESPONSE" | bash .github/skills/mcp-client/scripts/parse-response.sh
```

Or source it as a shell function for repeated use within a single session:

```bash
source .github/skills/mcp-client/scripts/parse-response.sh
RESPONSE=$(curl -sk ... )
parse_mcp_response "$RESPONSE"
```

### Without Python (grep/sed fallback)

```bash
echo "$RESPONSE" | sed 's/^data: //' | grep -oP '"text"\s*:\s*"[^"]*"' | sed 's/"text"\s*:\s*"//;s/"$//'
```

## Error Handling

### Session Expired

Response: `{"jsonrpc":"2.0","error":{"code":-32600,"message":"Invalid session"}}`

Fix: Re-initialize the session for that server using the reinitialize script: `bash .github/skills/mcp-client/scripts/reinitialize.sh <server-name> <server-url>`

### Server Unreachable

Fix: Add timeouts to all curl calls. If unreachable, proceed without that server. The catalog file should say "UNREACHABLE".

```bash
curl -sk --connect-timeout 10 --max-time 30 ...
```

### Tool Not Found

Response: `{"jsonrpc":"2.0","error":{"code":-32601,"message":"Method not found"}}`

Fix: The tool name is wrong. Re-read the catalog file to verify the exact tool name.

### Rate Limiting

Some servers may rate-limit. Best practices:
- Cache tool results within a session — don't re-query identical questions
- Use specific queries ("Pageable default page size") not broad ones ("pagination")
- For `tools/list` — call once, read from catalog file afterwards

## Re-initializing a Single Server

If a session expires mid-workflow, use the re-initialization script:

```bash
bash .github/skills/mcp-client/scripts/reinitialize.sh <server-name> <server-url>
# Example:
bash .github/skills/mcp-client/scripts/reinitialize.sh context7 https://mcp.context7.com/mcp
```

The script:
1. Initializes a new session with the server
2. Sends the `initialized` notification
3. Updates the Session ID in the existing catalog file (`.github/mcp-servers/mcp-catalog-{server}.md`)
