---
name: comprehensive_search
description: Perform hybrid semantic and keyword search across ING SCS documentation and codebase. Use when you need to answer complex queries combining conceptual and technical requirements.
---

## Usage

This skill provides scripts to perform a comprehensive search using the MCP tool `comprehensive_search`.

### Bash Script Example

```sh
#!/bin/bash
# Usage: ./comprehensive_search.sh '<question>'
curl -k -X POST "https://scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int/mcp/comprehensive_search" \
  -H "Content-Type: application/json" \
  -d '{"question": "'$1'", "k": 5, "include_content": true, "include_metadata": true}'
```

### Batch Script Example

```bat
:: Usage: comprehensive_search.bat <question>
curl -k -X POST "https://scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int/mcp/comprehensive_search" ^
  -H "Content-Type: application/json" ^
  -d "{"question": "%1", "k": 5, "include_content": true, "include_metadata": true}"
```
