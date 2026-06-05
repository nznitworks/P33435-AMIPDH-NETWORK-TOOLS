# ING Agent Skill Generator

This repository provides two agent skills for generating agent skills from MCP tools. The goal is to bridge the gap between MCP, which provides good seperation of concerns through its client-server architecture and dynamic tool discovery, and agent skills, which provide progressive disclosure and additonal context for agents, such as tool use instructions or workflows.

Both agent skills connect to remote MCP servers to create hybrid agent skills from MCP tools that store essential knowledge locally while enabling dynamic MCP lookups for deeper details. Both use the same skill structure but differ in how the generated skills access MCP servers for more details.

## Skill Structure
```
{skill-name}/
├── SKILL.md                    # Core instructions
├── references/                 # List of MCP servers to generate skills for & best practices
└── scripts/                    # Scripts to find MCP server's tools and validation of generated skills
```

## [agent-skills-from-mcp-generator-with-curl-examples](.github/skills/agent-skills-from-mcp-generator-with-curl-examples/SKILL.md)
- **Purpose:** Create agent skills from MCP tools with cURL examples.
- **Output:** Produces cURL command examples for agents to access deeper details via MCP servers. The agent is responsible for creating and executing the concrete requests.

## [agent-skills-from-mcp-generator-with-scripts](.github/skills/agent-skills-from-mcp-generator-with-scripts/SKILL.md)
- **Purpose:** Create agent skills from MCP tools with ready-to-use shell scripts.
- **Output:** Produces POSIX shell (sh/bash) and Batch (.bat/.cmd) scripts for agents to access deeper details via MCP servers.

## Comparison of the two approaches 
```
┌──────────────────────┬───────────────────────────────────────────────┬──────────────────────────────────────┐
│ Factor               │ Curl Examples                                 │ Scripts                              │
├──────────────────────┼───────────────────────────────────────────────┼──────────────────────────────────────┤
│ Context window       │ Examples inline in SKILL.md                   │ Agents must read script files too    │
├──────────────────────┼───────────────────────────────────────────────┼──────────────────────────────────────┤
│ Agent reliability    │ Risk of errors in complex commands            │ Can be tested at creation time       │
├──────────────────────┼───────────────────────────────────────────────┼──────────────────────────────────────┤
│ Flexibility          │ Agents adapt parameters easily                │ Requires editing scripts for changes │
├──────────────────────┼───────────────────────────────────────────────┼──────────────────────────────────────┤
│ Cross-platform       │ curl is universal                             │ Need both shell + batch variants     │
├──────────────────────┼───────────────────────────────────────────────┼──────────────────────────────────────┤
│ Transparency         │ Only example tool calls in skill              │ See exactly what's called in script  │
├──────────────────────┼───────────────────────────────────────────────┼──────────────────────────────────────┤
│ Skill file count     │ Minimal (SKILL.md + refs)                     │ More files (scripts dir)             │
├──────────────────────┼───────────────────────────────────────────────┼──────────────────────────────────────┤
│ Error handling       │ Agent-dependent                               │ Can be built into scripts            │
├──────────────────────┼───────────────────────────────────────────────┼──────────────────────────────────────┤
│ Instrumentation      │ Limited (agent must add logic)                │ Easy: add logging/tracing to scripts │
├──────────────────────┼───────────────────────────────────────────────┼──────────────────────────────────────┤
│ Onboarding           │ Self-documenting                              │ Learn script interfaces              │
└──────────────────────┴───────────────────────────────────────────────┴──────────────────────────────────────┘
```

---

For more information, refer to the skill documentation or contact the maintainers.
This repository is created and initialized by IRG. To learn more about the IRG, please visit https://theforge.ing.net/product/42426/documentation/