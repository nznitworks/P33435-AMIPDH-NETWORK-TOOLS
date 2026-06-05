---
name: agent-skills-from-mcp-generator-with-scripts
description: Create agent skills from MCP tools. Use when users want to create a skill that teaches agents about how to use MCP servers, for example to access knowledge about an internal ING technology, library, framework, or service. Creates ready to use sh / bash (POSIX shell) and Batch (.bat, .cmd) scripts to access MCP servers for deeper details.
---

# ING Skill Generator

Create hybrid agent skills from MCP tools that store essential knowledge locally while enabling dynamic MCP lookups for deeper details.

### Key Principles

- **Frontmatter is critical**: `name` and `description` determine when the skill triggers—be clear and comprehensive
- **Concise is key**: Only include what agents don't already know; context window is shared
- **No duplication**: Information lives in SKILL.md OR reference files, not both

## Learn MCP Tools

Call the script [scripts/get_available_mcp_tools.py](scripts/get_available_mcp_tools.py) for each available MCP server in [references/mcp-servers.md](references/mcp-servers.md). For example, use `python get_available_mcp_tools.py --host scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int --port 443 --use-https --no-verify-ssl` to identify available tools for investigation and skill generation.

## Creation Process

### Step 1: Investigate the Topic

Build deep understanding using the previously discovered MCP tools in three phases:

**Phase 1 - Scope Discovery:**
Discover topics, subtopics, and key concepts to create a mental model of the technology. Use broad queries to identify important areas.

**Phase 2 - Depth:**
Perform comprehensive investigation of each key area, using a mix of broad and specific queries to gather detailed information, code samples, and best practices.

### Step 2: Generate the Skills

Use the appropriate best-practices from [skill-instructions.md](references/skill-intructions.md) to create a skill that balances local content with dynamic MCP lookups. Store foundational knowledge and common patterns locally, while enabling dynamic fetching for exhaustive references and situational information.

Provide clear instructions in the SKILL.md on when to use local content vs when to call specific MCP tools for deeper investigation. Create sh / bash (POSIX shell) and Batch (.bat, .cmd) scripts in the `scripts/` directory for calling the MCP tools using curl requests, like the example requests below.

```
# Initialize session (get session ID from response header)
SESSION_ID=$(curl -sk -X POST '{MCP_SERVER_URL}' \\
  -H 'Content-Type: application/json' \\
  -H 'Accept: application/json, text/event-stream' \\
  -d '{{"jsonrpc":"2.0","id":1,"method":"initialize","params":{{"protocolVersion":"2024-11-05","capabilities":{{}},"clientInfo":{{"name":"agent","version":"1.0"}}}}}}' \\
  -i 2>&1 | grep -i 'mcp-session-id' | cut -d: -f2 | tr -d ' \\r')

# Call {tool_name}
curl -sk -X POST '{MCP_SERVER_URL}' \\
  -H 'Content-Type: application/json' \\
  -H 'Accept: application/json, text/event-stream' \\
  -H "mcp-session-id: $SESSION_ID" \\
  -d '{{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{{"name":"{tool_name}","arguments":{args_json_indented}}}}}'
```

#### Generated Skill Structure

```
{skill-name}/
├── SKILL.md                    # Core knowledge + Learn MCP guidance
├── references/                 # Detailed local documentation (if needed)
└── scripts/                    # Code samples (if needed)
```

#### Balance Local vs Dynamic Content

**Store locally when:**
- Foundational (needed for any task)
- Frequently accessed
- Stable (won't change)
- Hard to find via search

**Keep dynamic when:**
- Exhaustive reference (too large)
- Version-specific
- Situational (specific tasks only)
- Well-indexed (easy to search)

### Step 3: Validate

1. Review: Is local content sufficient for common tasks?
2. Test: Do suggested search queries return useful results?
3. Verify: Do code samples run without errors?
4. Run [/scripts/validate_skill.py](scripts/validate_skill.py) against the generated skill to check for common issues and ensure it meets best practices.

## Common Investigation Patterns

### For SCS-AI MCP Server
    1. ing-specific-topics 
    2. list_file_types 
    3. comprehensive_search
