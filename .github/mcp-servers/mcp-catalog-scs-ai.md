# MCP Catalog: scs-ai

**Session ID:** `8eec3251032f4340a4aa279892e38f99`
**URL:** `https://scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int/mcp/`
**When to use:** ING platform knowledge: Helm charts, Autobahn CI/CD pipelines, ICHP-DE container deployment, Cert2Go certificate management, CyberArk access patterns, Oracle/Databahn database standards, SCS architecture guidelines, base images, CI Portal.

---

## Available Tools (3)

### `ing-specific-topics`

Retrieves complete ING SCS documentation for specific topics. Returns full instruction files for coding guidance.

AVAILABLE TOPICS & ACTUAL CONTENTS:
• 'autobahn': Autobahn – Main ING reference for CI/CD pipelines templates in Azure DevOps (OnePipeline), build and deployment processes on ICHP-DE, ICHP, and Public Cloud Foundation (Nebula).
  └─ Subtopic: 'error-guide' - Autobahn Templates Error Guide - Troubleshooting for Azure DevOps Pipeline Issues, Build Errors, Deploy Failures and Global Service Dependencies (1/5, more available)
      • Subsubtopic: 'application-startup' - Autobahn Application Startup Error Guide - Troubleshooting certificate secrets, SSL keystore, pod mount issues and identity configuration (1/6, more available)
• 'best-practices-common': Foundational best practices that apply to every project, regardless of programming language, framework, or platform. This set forms the mandatory baseline for all quality and architecture evaluations. Always load this topic first before applying any technology- or platform-specific best-practice sets.
  └─ Subtopic: 'api-design' - RESTful API design best practices that apply regardless of framework. No Spring, no Express, no Django — pure HTTP/REST principles. (1/6, more available)
• 'best-practices-springboot': Spring Boot–specific best practices. Complements the common best practices with Spring annotations, conventions, and tooling. Always load best-practices-common first.
  └─ Subtopic: 'api' - Spring-specific validation best practices (@Valid, Bean Validation) and exception handling (@RestControllerAdvice). (1/6, more available)
• 'cert2go': Cert2Go - Automated certificate management for SCS containers including requesting, linking namespaces to assets, receiving certificates and renewal processes
  └─ Subtopic: 'automated-renewal' - Cert2Go Automated Renewal - Certificate lifecycle management with Spring Boot auto-restart, health endpoints and file monitoring for seamless certificate updates (1/6, more available)
• 'ci-portal': CI Portal - Central platform for managing deployments, releases, and database operations for Oracle DB and Ansible Tower applications with role-based access control, GDPR compliance, and production safeguards.
  └─ Subtopic: 'ansible' - Ansible-Deployments - Guide to deploying applications via Ansible through CI Portal, covering deployment creation, package selection, and IPC-specific configurations. (1/8, more available)
• 'ichpde': ICHP-DE Platform - ING Container Hosting Platform Deutschland for OpenShift clusters with namespace ordering, SCS applications, TPA support, onboarding, base images and platform configuration
  └─ Subtopic: 'base-images' - ICHPDE Base Images - Daily built DE container images with ING root certificates, OpenJDK and memory optimization for Azure DevOps (1/12, more available)
• 'ing-cyberark': cp-javalib – CyberArk Access for ING-DiBa
  └─ No subtopics available.
• 'ing-scs': ING SCS (Self-Contained System) Developer Guide - Comprehensive guide for building cloud-native, stateless microservices on ICHP-DE using Spring Boot, covering core principles, configuration, health monitoring, and deployment best practices.
  └─ Subtopic: 'container-helm' - ING Helm & Kubernetes Guide (1/5, more available)
• 'merak': Merak documentation
  └─ Subtopic: 'explanation' - Touchpoint Mesh (1/6, more available)
      • Subsubtopic: 'advanced-cia' - Advanced Cia documentation (1/60, more available)
• 'oracle': Oracle Database - Best practices and standards for Oracle SQL and PL/SQL development in Spring Boot applications and Databahn scripts, covering security, performance optimization, naming conventions, and compliance requirements.
  └─ Subtopic: 'databahn' - Oracle SQL & PL/SQL Databahn Instructions - Standards for Oracle SQL and PL/SQL code in Databahn scripts, defining naming conventions, allowed syntax, and structural requirements for database objects. (1/2, more available)


USAGE: Use when you need complete documentation for a known topic. For exploration or mixed queries, use comprehensive_search first - it provides topic suggestions in metadata.

LIMITATIONS: Fixed topic set only. Returns entire instruction files (large content). No search within topics.

RESPONSE: Complete documentation as context-only JSON for agent processing.

| Parameter | Required | Description |
|-----------|:--------:|-------------|
| `topic_name` | YES | Hierarchical topic name in format 'topic' or 'topic_subtopic' or 'topic_subtopic_subsubtopic'. Use the response metadata to discover available topics and navigate the hierarchy. Examples: 'autobahn', 'autobahn_how-tos', 'autobahn_how-tos_azure-devops' |

**Curl — execute EXACTLY as shown, only replace `<values>` with actual values:**
```bash
curl -sk --max-time 30 --post301 --post302 --post303 -X POST "https://scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int/mcp/" \\
  -H "Content-Type: application/json" \\
  -H "Accept: application/json, text/event-stream" \\
  -H "Mcp-Session-Id: 8eec3251032f4340a4aa279892e38f99" \\
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"ing-specific-topics","arguments":{"topic_name":"<topic_name>"}}}'
```
Do NOT add extra parameters. Do NOT change headers. Only replace `<...>` placeholders.

### `list_file_types`

AGENT WORKFLOW: 1) discover_documentation_topics → 2) ing-specific-topics → 3) list_file_types → 4) comprehensive_search
Discovers available file types and their metadata fields for precise search filtering within ING self contained system (SCS) configuration or codebase. Essential prerequisite for any filtered search operation to understand available metadata structure. PROCESS: 1. Returns complete mapping of file types to their available metadata fields 2. No input validation required - always returns current schema (SEND EMPTY {} AS NO PARAMETER NEEDED) 3. Use returned fields to construct accurate metadata_filter parameters for comprehensive_search toolSELECTION CRITERIA: - Call BEFORE a search with metadata filtering when exact metadata fields to filter are unknown - When user asks 'what can I search for?' or 'what fields are available?' - When constructing complex metadata filters RESPONSE FORMAT: - Dictionary with file types as keys and metadata field arrays as values - Example: {'java': ['class_name', 'package', 'method_name'], 'yaml': ['service_name', 'namespace']} 

**Curl — execute EXACTLY as shown, only replace `<values>` with actual values:**
```bash
curl -sk --max-time 30 --post301 --post302 --post303 -X POST "https://scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int/mcp/" \\
  -H "Content-Type: application/json" \\
  -H "Accept: application/json, text/event-stream" \\
  -H "Mcp-Session-Id: 8eec3251032f4340a4aa279892e38f99" \\
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"list_file_types","arguments":{}}}'
```
Do NOT add extra parameters. Do NOT change headers. Only replace `<...>` placeholders.

### `comprehensive_search`

AGENT WORKFLOW: 1) discover_documentation_topics → 2) ing-specific-topics → 3) list_file_types → 4) comprehensive_search
Performs hybrid search combining semantic understanding with exact keyword matching using Reciprocal Rank Fusion. Default choice for complex queries mixing conceptual and technical elements, or when search approach is uncertain. 

If the user query is too unspecific or yields no results, the agent should ask the user for more context or technical keywords. For example: - Which technical terms, class names, method names, API endpoints, configuration properties, error messages, or log entries should be searched? - Which repository or file path should be searched? - What is the file type (e.g. java, yaml, markdown, xml)? - Is there a specific class name, package, or method relevant to your query? - For configuration files: Is there a specific path in YAML or indentation level? - For markdown files: Is there a heading, language, or code block language to focus on? - For XML files: Is there a specific xpath or tag? - For Helm templates or Azure pipelines: Is there pipeline section or a specific template to consider? 

PROCESS: 1. Simultaneously execute semantic vector search and BM25 keyword search 2. Apply Reciprocal Rank Fusion to combine and rank results from both methods 3. Filter by metadata (MUST USE 'list_file_types' FOR AVAILABLE FIELDS) 4. Return unified results leveraging strengths of both search approaches 

SELECTION CRITERIA - Use for: - Complex queries mixing 'how to' with specific API names or frameworks - Questions where semantic OR keyword search alone might miss relevant content - Uncertain cases where optimal search method is unclear - Comprehensive coverage requirements - Results with relevance below 0.5 are filtered out to ensure quality

STRENGTHS: - Combines semantic understanding with exact term matching - Higher recall rate by leveraging both search methodologies - Balanced results for queries with mixed conceptual/technical elements - Robust fallback when individual search methods have limitations 

LIMITATIONS: - May miss exact API names or specific technical identifiers - Less effective for precise configuration parameters or error messages 

| Parameter | Required | Description |
|-----------|:--------:|-------------|
| `question` | YES | Complex question combining conceptual understanding with specific technical requirements. Example: 'How to implement OAuth2 authentication using CyberArk in Spring Boot microservices?' |
| `k` | no | Number of documents to return (1-20, default: 5) |
| `include_content` | no | Include full document content for comprehensive implementation details |
| `include_metadata` | no | Include complete metadata from both semantic and keyword search sources |
| `metadata_filter` | no | Filter by file type or source metadata. ALWAYS CALL 'list_file_types' FIRST for available fields. Supported operators: $eq (equals), $ne (not equals), $in (in list), $nin (not in list), $gt/$gte/$lt/$lte (numeric comparisons). You can combine filters using AND, OR, NOT. Examples: - Simple: {'file_type': {'$eq': 'java'}} - Multiple: {'AND': [{'file_type': {'$eq': 'java'}}, {'package': {'$in': ['com.ing', 'com.company']}}]} - OR: {'OR': [{'file_type': {'$eq': 'java'}}, {'file_type': {'$eq': 'yaml'}}]} - NOT: {'NOT': {'deprecated': {'$eq': True}}} - Numeric: {'chunk_size': {'$gte': 500}} - Complex: {'AND': [{'file_type': {'$eq': 'java'}}, {'package': {'$in': ['com.ing']}}, {'chunk_size': {'$gte': 500}}]} Available metadata fields depend on file type. Use 'list_file_types' to discover all options.  |
| `diversify_results` | no | Apply MMR diversification to reduce similar results and provide varied perspectives |

**Curl — execute EXACTLY as shown, only replace `<values>` with actual values:**
```bash
curl -sk --max-time 30 --post301 --post302 --post303 -X POST "https://scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int/mcp/" \\
  -H "Content-Type: application/json" \\
  -H "Accept: application/json, text/event-stream" \\
  -H "Mcp-Session-Id: 8eec3251032f4340a4aa279892e38f99" \\
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"comprehensive_search","arguments":{"question":"<question>"}}}'
```
Do NOT add extra parameters. Do NOT change headers. Only replace `<...>` placeholders.

