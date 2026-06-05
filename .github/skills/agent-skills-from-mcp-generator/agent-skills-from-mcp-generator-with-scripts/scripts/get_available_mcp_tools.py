import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

class MCPClient:
    """Client for connecting to MCP server and retrieving tool definitions."""

    def __init__(self, host: str = "localhost", port: int = 8000, use_https: bool = False, verify_ssl: bool = True):
        protocol = "https" if use_https else "http"
        self.base_url = f"{protocol}://{host}:{port}"
        self.mcp_url = f"{self.base_url}/mcp/"
        self.session_id = None
        self.client = httpx.Client(timeout=30.0, verify=verify_ssl)

    def check_health(self) -> bool:
        """Check if the MCP server is running and healthy."""
        try:
            response = self.client.get(f"{self.base_url}/health")
            return response.status_code == 200
        except Exception as e:
            print(f"Health check failed: {e}")
            return False

    def initialize(self) -> bool:
        """Initialize the MCP session and get a session ID."""
        request_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "skills-generator-genai",
                    "version": "1.0.0"
                }
            }
        }

        response = self.client.post(
            self.mcp_url,
            json=request_payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream"
            }
        )

        if response.status_code != 200:
            print(f"Initialize failed: {response.status_code} - {response.text}")
            return False

        self.session_id = response.headers.get("mcp-session-id")
        if not self.session_id:
            print("Warning: No session ID received from server")
            return False

        return True
    
    def _parse_sse_response(self, text: str) -> Dict[str, Any]:
        """Parse Server-Sent Events response format."""
        for line in text.split("\n"):
            line = line.strip()
            if line.startswith("data:"):
                data = line[5:].strip()
                if data:
                    try:
                        return json.loads(data)
                    except json.JSONDecodeError:
                        continue
        raise Exception(f"Could not parse SSE response: {text[:500]}")

    def _call_mcp(self, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Make a JSON-RPC call to the MCP server."""
        if not self.session_id:
            raise Exception("Session not initialized. Call initialize() first.")

        request_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params or {}
        }

        response = self.client.post(
            self.mcp_url,
            json=request_payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "mcp-session-id": self.session_id
            }
        )

        if response.status_code != 200:
            raise Exception(f"MCP call failed with status {response.status_code}: {response.text}")

        content_type = response.headers.get("content-type", "")
        if "text/event-stream" in content_type:
            return self._parse_sse_response(response.text)
        else:
            return response.json()


    def list_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools from MCP server."""
        result = self._call_mcp("tools/list")
        if "result" in result:
            return result["result"].get("tools", [])
        elif "tools" in result:
            return result.get("tools", [])
        return []
    
    def close(self):
        """Close the HTTP client."""
        self.client.close()


def main():
    # Default remote MCP server configuration
    DEFAULT_HOST = "scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int"
    DEFAULT_PORT = 443

    parser = argparse.ArgumentParser(
        description="Get available MCP tools from the server using GenAI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
  python get_available_mcp_tools.py --host scsmcpserver.dev-delivserv-02.apps.test01.ichp.corp.int --port 443
        """
    )

    parser.add_argument("--host", type=str, default=DEFAULT_HOST, help="MCP server host (default: %(default)s)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="MCP server port (default: %(default)s)")
    parser.add_argument("--use-https", action="store_true", help="Use HTTPS to connect to the MCP server")
    parser.add_argument("--no-verify-ssl", action="store_true", help="Disable SSL certificate verification (not recommended)")

    args = parser.parse_args()

    client = MCPClient(host=args.host, port=args.port, use_https=args.use_https, verify_ssl=not args.no_verify_ssl)

    if not client.check_health():
        print(f"Error: MCP server at {args.host}:{args.port} is not healthy or reachable.")
        sys.exit(1)

    if not client.initialize():
        print("Error: Failed to initialize MCP session.")
        sys.exit(1)

    print("✅ Session initialized")

    # List all tools
    print("📋 Fetching available tools...")
    try:
        tools = client.list_tools()
    except Exception as e:
        print(f"❌ Failed to list tools: {e}")
        sys.exit(1)

    if not tools:
        print("⚠️ No tools found on the MCP server.")
    else:
        print(f"✅ Found {len(tools)} tools:")
        print(json.dumps(tools, indent=2))


if __name__ == "__main__":
    main()