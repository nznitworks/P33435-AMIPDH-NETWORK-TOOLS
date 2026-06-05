#!/usr/bin/env bash
# MCP Discovery — Pure bash, zero external dependencies.
# Initializes MCP server sessions, discovers tools, writes catalog files.
#
# Usage: bash .github/skills/mcp-client/scripts/discover.sh

set -uo pipefail

SERVERS_FILE="${1:-.github/skills/mcp-client/servers.json}"
CATALOG_DIR="${2:-.github/mcp-servers}"
mkdir -p "$CATALOG_DIR"

if [[ ! -f "$SERVERS_FILE" ]]; then
  echo "ERROR: servers.json not found at $SERVERS_FILE" >&2
  exit 1
fi

HEADER_FILE=$(mktemp)
RESPONSE_FILE=$(mktemp)
trap "rm -f '$HEADER_FILE' '$RESPONSE_FILE'" EXIT

# --- Parse servers.json with awk (no python/jq needed) ---
SERVER_NAMES=$(awk -F'"' '/^[[:space:]]*"[a-zA-Z0-9_-]+"[[:space:]]*:[[:space:]]*\{/ { print $2 }' "$SERVERS_FILE")

for SERVER_NAME in $SERVER_NAMES; do

  # Extract url
  SERVER_URL=$(awk -v name="$SERVER_NAME" '
    BEGIN { found=0 }
    $0 ~ "\"" name "\"" && /\{/ { found=1; next }
    found && /\"url\"/ {
      gsub(/.*\"url\"[[:space:]]*:[[:space:]]*\"/, "")
      gsub(/\".*/, "")
      print; exit
    }
    found && /^\s*\}/ { exit }
  ' "$SERVERS_FILE")

  # Extract when
  SERVER_WHEN=$(awk -v name="$SERVER_NAME" '
    BEGIN { found=0 }
    $0 ~ "\"" name "\"" && /\{/ { found=1; next }
    found && /\"when\"/ {
      gsub(/.*\"when\"[[:space:]]*:[[:space:]]*\"/, "")
      gsub(/\"[,[:space:]]*$/, "")
      print; exit
    }
    found && /^\s*\}/ { exit }
  ' "$SERVERS_FILE")

  # Extract tools filter (comma-separated tool names, empty = all)
  TOOLS_FILTER=$(awk -v name="$SERVER_NAME" '
    BEGIN { found=0 }
    $0 ~ "\"" name "\"" && /\{/ { found=1; next }
    found && /\"tools\"/ {
      gsub(/.*\[/, ""); gsub(/\].*/, "")
      gsub(/"/, ""); gsub(/[[:space:]]/, "")
      print; exit
    }
    found && /^\s*\}/ { exit }
  ' "$SERVERS_FILE")

  echo "=== Connecting to $SERVER_NAME ($SERVER_URL) ==="

  # 1. Initialize session
  curl -sk \
    --connect-timeout 10 --max-time 15 \
    --post301 --post302 --post303 \
    -X POST "$SERVER_URL" \
    -H 'Content-Type: application/json' \
    -H 'Accept: application/json, text/event-stream' \
    -D "$HEADER_FILE" \
    -o "$RESPONSE_FILE" \
    -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"copilot-agent","version":"1.0"}}}' \
    2>/dev/null

  SESSION_ID=$(grep -i 'mcp-session-id' "$HEADER_FILE" 2>/dev/null | head -1 | cut -d: -f2 | tr -d ' \r\n')

  if [[ -z "$SESSION_ID" ]]; then
    echo "WARNING: $SERVER_NAME — no session ID received."
    echo "# MCP Catalog: $SERVER_NAME — UNREACHABLE" > "$CATALOG_DIR/mcp-catalog-${SERVER_NAME}.md"
    continue
  fi

  echo "  Session ID: $SESSION_ID"

  # 2. Send initialized notification
  curl -sk --max-time 10 \
    --post301 --post302 --post303 \
    -X POST "$SERVER_URL" \
    -H 'Content-Type: application/json' \
    -H 'Accept: application/json, text/event-stream' \
    -H "Mcp-Session-Id: $SESSION_ID" \
    -d '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
    > /dev/null 2>&1

  # 3. Discover tools
  curl -sk --max-time 30 \
    --post301 --post302 --post303 \
    -X POST "$SERVER_URL" \
    -H 'Content-Type: application/json' \
    -H 'Accept: application/json, text/event-stream' \
    -H "Mcp-Session-Id: $SESSION_ID" \
    -o "$RESPONSE_FILE" \
    -d '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' \
    2>/dev/null

  # 4. Generate catalog — pure awk, no python
  CATALOG_FILE="$CATALOG_DIR/mcp-catalog-${SERVER_NAME}.md"

  # Clean response (handle SSE data: prefix)
  CLEAN=$(cat "$RESPONSE_FILE" | sed 's/^data: //' | tr -d '\n\r')

  if ! echo "$CLEAN" | grep -q '"result"'; then
    echo "# MCP Catalog: $SERVER_NAME — TOOL DISCOVERY FAILED" > "$CATALOG_FILE"
    echo "" >> "$CATALOG_FILE"
    echo "Raw response: $(cat "$RESPONSE_FILE" | head -c 2000)" >> "$CATALOG_FILE"
    echo "  TOOL DISCOVERY FAILED"
    continue
  fi

  # Generate catalog using awk
  echo "$CLEAN" | awk -v server_name="$SERVER_NAME" \
    -v session_id="$SESSION_ID" \
    -v server_url="$SERVER_URL" \
    -v server_when="$SERVER_WHEN" \
    -v tools_filter="$TOOLS_FILTER" \
  '
  function extract_string(json, key,    pattern, val, start, i, c, prev) {
    pattern = "\"" key "\":\""
    start = index(json, pattern)
    if (start == 0) return ""
    val = ""
    start += length(pattern)
    for (i = start; i <= length(json); i++) {
      c = substr(json, i, 1)
      prev = (i > start) ? substr(json, i-1, 1) : ""
      if (c == "\"" && prev != "\\") break
      val = val c
    }
    # Unescape
    gsub(/\\n/, "\n", val)
    gsub(/\\t/, "\t", val)
    gsub(/\\"/, "\"", val)
    gsub(/\\\\/, "\\", val)
    return val
  }

  function extract_balanced(json, key,    pattern, start, depth, i, c, result) {
    pattern = "\"" key "\":{"
    start = index(json, pattern)
    if (start == 0) return ""
    start += length(pattern)
    depth = 1; result = ""
    for (i = start; i <= length(json) && depth > 0; i++) {
      c = substr(json, i, 1)
      if (c == "{") depth++
      else if (c == "}") depth--
      if (depth > 0) result = result c
    }
    return result
  }

  function extract_array(json, key,    pattern, start, depth, i, c, result) {
    pattern = "\"" key "\":["
    start = index(json, pattern)
    if (start == 0) return ""
    start += length(pattern)
    depth = 1; result = ""
    for (i = start; i <= length(json) && depth > 0; i++) {
      c = substr(json, i, 1)
      if (c == "[") depth++
      else if (c == "]") depth--
      if (depth > 0) result = result c
    }
    return result
  }

  BEGIN {
    # Parse tools filter
    split(tools_filter, filter_arr, ",")
    filter_count = 0
    for (k in filter_arr) if (filter_arr[k] != "") filter_count++
  }

  {
    json = $0

    # Extract tools array content
    tools_content = extract_array(json, "tools")
    if (tools_content == "") { print "# MCP Catalog: " server_name " — NO TOOLS FOUND"; exit }

    # Split tools by },{ boundary — add marker before each tool
    gsub(/\},\{\"name\"/, "}\n{\"name\"", tools_content)
    # First tool might not have leading }
    n = split(tools_content, tool_blocks, "\n")

    # Header
    print "# MCP Catalog: " server_name
    print ""
    print "**Session ID:** `" session_id "`"
    print "**URL:** `" server_url "`"
    print "**When to use:** " server_when
    print ""
    print "---"
    print ""

    # Count tools (after filtering)
    tool_count = 0
    for (t = 1; t <= n; t++) {
      tname = extract_string(tool_blocks[t], "name")
      if (tname == "") continue
      # Apply filter
      if (filter_count > 0) {
        found_in_filter = 0
        for (k in filter_arr) if (filter_arr[k] == tname) found_in_filter = 1
        if (!found_in_filter) continue
      }
      tool_count++
    }
    # If filter resulted in 0 tools, disable filter (invalid names)
    if (filter_count > 0 && tool_count == 0) {
      filter_count = 0
      tool_count = n
    }

    print "## Available Tools (" tool_count ")"
    print ""

    # Process each tool
    for (t = 1; t <= n; t++) {
      block = tool_blocks[t]
      tname = extract_string(block, "name")
      if (tname == "") continue

      # Apply filter
      if (filter_count > 0) {
        found_in_filter = 0
        for (k in filter_arr) if (filter_arr[k] == tname) found_in_filter = 1
        if (!found_in_filter) continue
      }

      tdesc = extract_string(block, "description")
      print "### `" tname "`"
      print ""
      print tdesc
      print ""

      # Extract inputSchema properties
      schema = extract_balanced(block, "inputSchema")
      if (schema != "") {
        props = extract_balanced(block, "properties")
        required_str = extract_array(block, "required")

        if (props != "") {
          print "| Parameter | Required | Description |"
          print "|-----------|:--------:|-------------|"

          # Split properties by }," boundary
          gsub(/\},\"/, "}\n\"", props)
          pn = split(props, prop_blocks, "\n")
          for (p = 1; p <= pn; p++) {
            # Extract parameter name (first quoted string)
            pname = prop_blocks[p]
            gsub(/^"/, "", pname)
            sub(/".*/, "", pname)
            if (pname == "" || pname == "type") continue

            pdesc = extract_string(prop_blocks[p], "description")
            is_required = (index(required_str, "\"" pname "\"") > 0) ? "YES" : "no"
            print "| `" pname "` | " is_required " | " pdesc " |"
          }
          print ""
        }
      }

      # Curl template
      print "**Curl — execute EXACTLY as shown, only replace `<values>` with actual values:**"
      print "```bash"
      printf "curl -sk --max-time 30 --post301 --post302 --post303 -X POST \"%s\" \\\\\n", server_url
      print "  -H \"Content-Type: application/json\" \\\\"
      print "  -H \"Accept: application/json, text/event-stream\" \\\\"
      printf "  -H \"Mcp-Session-Id: %s\" \\\\\n", session_id

      # Build arguments placeholder
      args = ""
      if (schema != "") {
        req_str = extract_array(block, "required")
        gsub(/"/, "", req_str)
        rn = split(req_str, req_arr, ",")
        for (r = 1; r <= rn; r++) {
          rname = req_arr[r]
          gsub(/[[:space:]]/, "", rname)
          if (rname != "") {
            if (args != "") args = args ","
            args = args "\"" rname "\":\"<" rname ">\""
          }
        }
      }
      printf "  -d \047{\"jsonrpc\":\"2.0\",\"id\":3,\"method\":\"tools/call\",\"params\":{\"name\":\"%s\",\"arguments\":{%s}}}\047\n", tname, args
      print "```"
      print "Do NOT add extra parameters. Do NOT change headers. Only replace `<...>` placeholders."
      print ""
    }
  }
  ' > "$CATALOG_FILE"

  TOOL_COUNT=$(grep -c "^### " "$CATALOG_FILE" 2>/dev/null || echo "0")
  echo "  Tools discovered: $TOOL_COUNT"
  echo ""

done

echo "=== MCP Discovery Complete ==="
ls -la "$CATALOG_DIR"/*.md 2>/dev/null
