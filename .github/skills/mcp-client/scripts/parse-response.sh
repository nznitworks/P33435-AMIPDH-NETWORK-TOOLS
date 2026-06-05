#!/usr/bin/env bash
# MCP Response Parser — Pure bash, zero external dependencies.
# Extracts text content from MCP tool call responses.
# Handles both JSON and SSE (Server-Sent Events) formats.
#
# Usage (pipe):
#   echo "$RESPONSE" | bash .github/skills/mcp-client/scripts/parse-response.sh
#
# Usage (argument):
#   bash .github/skills/mcp-client/scripts/parse-response.sh "$RESPONSE"

set -uo pipefail

if [[ $# -gt 0 ]]; then
  INPUT="$1"
else
  INPUT=$(cat)
fi

# Strip SSE "data: " prefix lines, collapse to single line
CLEAN=$(echo "$INPUT" | sed 's/^data: //' | tr -d '\n\r')

# Check for error
if echo "$CLEAN" | grep -q '"error"'; then
  ERROR_MSG=$(echo "$CLEAN" | sed 's/.*"message":"//' | sed 's/".*//')
  echo "ERROR: $ERROR_MSG" >&2
  exit 1
fi

# Extract text content from result.content array
# MCP responses have: {"result":{"content":[{"type":"text","text":"..."}]}}
# We extract all "text" values from content blocks
echo "$CLEAN" | awk '
{
  json = $0
  # Find all text fields after "content"
  content_start = index(json, "\"content\":[")
  if (content_start == 0) { print json; exit }
  
  rest = substr(json, content_start)
  
  # Extract each "text":"..." value
  while (1) {
    # Find next "text":" pattern
    pos = index(rest, "\"text\":\"")
    if (pos == 0) break
    
    rest = substr(rest, pos + 8)
    
    # Read until unescaped quote
    val = ""
    for (i = 1; i <= length(rest); i++) {
      c = substr(rest, i, 1)
      prev = (i > 1) ? substr(rest, i-1, 1) : ""
      if (c == "\"" && prev != "\\") break
      val = val c
    }
    rest = substr(rest, i + 1)
    
    # Unescape
    gsub(/\\n/, "\n", val)
    gsub(/\\t/, "\t", val)
    gsub(/\\"/, "\"", val)
    gsub(/\\\\/, "\\", val)
    
    print val
  }
}
'
