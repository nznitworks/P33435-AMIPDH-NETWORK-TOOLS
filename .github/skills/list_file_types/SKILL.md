---
name: list_file_types
description: Discover available file types and their metadata fields for precise search filtering within ING SCS configuration or codebase. Use when you need to know what file types and metadata fields are available for search.
---

## Usage

This skill provides scripts to list file types and their metadata fields using the MCP tool `list_file_types`.

### Bash Script Example

```sh
#!/bin/bash
curl -k -X POST "https://scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int/mcp/list_file_types" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### Batch Script Example

```bat
curl -k -X POST "https://scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int/mcp/list_file_types" ^
  -H "Content-Type: application/json" ^
  -d "{}"
```
