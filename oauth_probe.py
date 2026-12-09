import json
import requests

BASE = "https://ai.samokat.ru"
AUTH = "https://auth.samokat.ru"
URLS = [
    BASE + "/.well-known/oauth-protected-resource/mcp",
    BASE + "/.well-known/oauth-protected-resource",
    AUTH + "/.well-known/oauth-authorization-server",
    AUTH + "/.well-known/openid-configuration",
]
s = requests.Session()
s.headers.update({"Accept": "application/json, text/event-stream"})
report = {"base": BASE, "authorization_server": AUTH, "probes": []}

def record(url, method="GET", **kwargs):
    try:
        r = s.request(method, url, timeout=25, **kwargs)
        item = {
            "url": url, "method": method, "status": r.status_code,
            "content_type": r.headers.get("content-type"),
            "www_authenticate": r.headers.get("www-authenticate"),
            "location": r.headers.get("location"),
        }
        try:
            item["body"] = r.json()
        except Exception:
            item["body_preview"] = r.text[:1200]
        report["probes"].append(item)
        return r
    except Exception as e:
        report["probes"].append({"url": url, "method": method, "error": str(e)})
        return None

for url in URLS:
    record(url)

# A no-credential MCP initialize request reveals the required OAuth scopes.
record(BASE + "/mcp", "POST", json={
    "jsonrpc": "2.0", "id": 1, "method": "initialize",
    "params": {"protocolVersion": "2025-03-26", "capabilities": {},
               "clientInfo": {"name": "samokat-watch-oauth-probe", "version": "0.2.0"}}
}, headers={"Content-Type": "application/json",
            "Accept": "application/json, text/event-stream"})

print(json.dumps(report, ensure_ascii=False, indent=2))
with open("oauth-discovery.json", "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
