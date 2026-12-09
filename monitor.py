#!/usr/bin/env python3
"""Read-only Samokat MCP product search. Never mutates cart/orders/addresses."""
import json
import os
import sys
import time
from pathlib import Path

import requests

ENDPOINT = "https://ai.samokat.ru/mcp"
TOKEN = os.environ.get("SAMOKAT_ACCESS_TOKEN", "").strip()
QUERY = os.environ.get("PRODUCT_QUERY", "Eikosha Spirit Refill Squash")
OUT = Path("result.json")
TIMEOUT = 35


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)


if not TOKEN:
    fail("SAMOKAT_ACCESS_TOKEN secret is missing. Complete interactive Samokat OAuth first.")

session = requests.Session()
session.headers.update({
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
})
session_id = None
request_id = 0


def rpc(method, params=None, notification=False):
    global request_id, session_id
    body = {"jsonrpc": "2.0", "method": method}
    if not notification:
        request_id += 1
        body["id"] = request_id
    if params is not None:
        body["params"] = params
    headers = {}
    if session_id:
        headers["Mcp-Session-Id"] = session_id
    response = session.post(ENDPOINT, json=body, headers=headers, timeout=TIMEOUT)
    if response.status_code in (401, 403):
        fail("Samokat OAuth token was rejected or expired. Re-authorize interactively and update the GitHub secret.")
    response.raise_for_status()
    if response.headers.get("Mcp-Session-Id"):
        session_id = response.headers["Mcp-Session-Id"]
    if notification or response.status_code == 202 or not response.content:
        return None
    content_type = response.headers.get("Content-Type", "")
    if "text/event-stream" in content_type:
        data_lines = [line[5:].strip() for line in response.text.splitlines() if line.startswith("data:")]
        if not data_lines:
            fail("MCP returned an empty event stream.")
        payload = json.loads(data_lines[-1])
    else:
        payload = response.json()
    if "error" in payload:
        fail(f"MCP {method} failed: {payload['error']}")
    return payload.get("result", payload)


# MCP Streamable HTTP initialization
init = rpc("initialize", {
    "protocolVersion": "2025-03-26",
    "capabilities": {},
    "clientInfo": {"name": "samokat-watch", "version": "0.1.0"},
})
rpc("notifications/initialized", notification=True)

tools_result = rpc("tools/list", {})
tools = tools_result.get("tools", []) if isinstance(tools_result, dict) else []
if not tools:
    fail("No MCP tools were returned.")

# Search tool is explicitly read-only; do not call cart/address/order tools.
search_tools = [
    t for t in tools
    if "search" in t.get("name", "").lower()
    and ("product" in t.get("name", "").lower() or "showcase" in t.get("name", "").lower())
]
if not search_tools:
    fail("Could not identify a product-search tool in tools/list. No tool was called.")

tool = search_tools[0]
schema = tool.get("inputSchema", {})
properties = schema.get("properties", {})
query_key = next(
    (k for k in properties if any(s in k.lower() for s in ("query", "search", "text", "name")) and properties[k].get("type") == "string"),
    None,
)
if not query_key:
    fail(f"Search tool {tool['name']} has no recognizable string query field; refusing to guess arguments.")

args = {query_key: QUERY}
# Add only clearly documented optional string parameters with safe defaults.
for key, spec in properties.items():
    if key == query_key or key in schema.get("required", []):
        continue
    if spec.get("type") == "string" and "limit" in key.lower():
        continue

result = rpc("tools/call", {"name": tool["name"], "arguments": args})
record = {
    "checked_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "query": QUERY,
    "tool": tool["name"],
    "arguments": args,
    "result": result,
}
OUT.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({
    "checked_at_utc": record["checked_at_utc"],
    "query": QUERY,
    "tool": tool["name"],
    "result": result,
}, ensure_ascii=False, indent=2))
