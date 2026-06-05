---
name: ing-specific-topics
description: Retrieve complete ING SCS documentation for specific topics. Use when you need full instruction files for coding guidance on ING SCS topics, subtopics, or subsubtopics.
---

## Usage

This skill provides scripts to retrieve documentation for a given ING SCS topic using the MCP tool `ing-specific-topics`.

### Bash Script Example

```sh
#!/bin/bash
# Usage: ./get_topic.sh <topic_name>
curl -k -X POST "https://scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int/mcp/ing-specific-topics" \
  -H "Content-Type: application/json" \
  -d '{"topic_name": "'$1'"}'
```

### Batch Script Example

```bat
:: Usage: get_topic.bat <topic_name>
curl -k -X POST "https://scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int/mcp/ing-specific-topics" ^
  -H "Content-Type: application/json" ^
  -d "{"topic_name": "%1"}"
```
