"""Minimal MCP server (stdio, JSON-RPC 2.0) — portfolio demo, fictional data only.
Implements initialize, tools/list, tools/call per Model Context Protocol basics."""
import sys, json

MANUAL = {
 "gearbox": "[S1] Gearbox oil temperature: reduce load to 50% above 75C for 10 min; shut down above 85C.",
 "vibration": "[S2] Vibration limits: shut down above 7.1 mm/s RMS; inspect main bearing and gearbox mounts.",
 "lockout": "[S8] Lockout/tagout: isolate electrical, hydraulic and rotational energy; apply personal lock and tag; verify zero energy.",
}
SENSORS = {"WTG-07": {"power_kw": 1450, "gearbox_temp_c": 82.4, "vibration_mm_s": 5.9, "status": "derated"},
           "WTG-12": {"power_kw": 1980, "gearbox_temp_c": 61.2, "vibration_mm_s": 2.8, "status": "normal"}}

TOOLS = [
 {"name":"search_manual","description":"Search maintenance manual sections by keyword. Read-only.",
  "inputSchema":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"]}},
 {"name":"get_sensor_status","description":"Get latest sensor status for a turbine. Read-only.",
  "inputSchema":{"type":"object","properties":{"turbine_id":{"type":"string"}},"required":["turbine_id"]}},
 {"name":"draft_work_order","description":"Draft a work order. Requires human approval before execution; never executes directly.",
  "inputSchema":{"type":"object","properties":{"turbine_id":{"type":"string"},"action":{"type":"string"},"approved":{"type":"boolean"}},"required":["turbine_id","action"]}},
]

def call_tool(name, args):
    if name == "search_manual":
        q = args["query"].lower()
        hits = [v for k, v in MANUAL.items() if k in q or any(w in v.lower() for w in q.split())]
        return "\n".join(hits) or "No matching manual section."
    if name == "get_sensor_status":
        s = SENSORS.get(args["turbine_id"])
        return json.dumps(s) if s else f"Unknown turbine {args['turbine_id']}"
    if name == "draft_work_order":
        if not args.get("approved"):
            return "BLOCKED: human approval required. Draft saved, not executed."
        return f"APPROVED: work order created for {args['turbine_id']}: {args['action']}"
    return f"Unknown tool {name}"

def handle(req):
    method, rid = req.get("method"), req.get("id")
    if method == "initialize":
        result = {"protocolVersion":"2024-11-05","capabilities":{"tools":{}},
                  "serverInfo":{"name":"industrial-ops-demo","version":"0.1.0"}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        p = req.get("params", {})
        text = call_tool(p.get("name"), p.get("arguments", {}))
        result = {"content":[{"type":"text","text":text}],"isError":False}
    elif method == "notifications/initialized":
        return None
    else:
        return {"jsonrpc":"2.0","id":rid,"error":{"code":-32601,"message":f"Method not found: {method}"}}
    return {"jsonrpc":"2.0","id":rid,"result":result}

for line in sys.stdin:
    line = line.strip()
    if not line: continue
    resp = handle(json.loads(line))
    if resp: print(json.dumps(resp), flush=True)
