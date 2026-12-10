"""Agent workflow demo: diagnose WTG-07 via MCP tools, with human-approval gate."""
import subprocess, json, sys, os
proc = subprocess.Popen([sys.executable, os.path.join(os.path.dirname(__file__), "mcp_server.py")],
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
_id = 0
def rpc(method, params=None):
    global _id; _id += 1
    proc.stdin.write(json.dumps({"jsonrpc":"2.0","id":_id,"method":method,"params":params or {}}) + "\n"); proc.stdin.flush()
    return json.loads(proc.stdout.readline())
def tool(name, args):
    r = rpc("tools/call", {"name": name, "arguments": args})
    return r["result"]["content"][0]["text"]

log = []
init = rpc("initialize"); log.append(f"initialize -> {init['result']['serverInfo']}")
tools = rpc("tools/list")["result"]["tools"]; log.append(f"tools/list -> {[t['name'] for t in tools]}")
status = json.loads(tool("get_sensor_status", {"turbine_id": "WTG-07"})); log.append(f"get_sensor_status(WTG-07) -> {status}")
manual = tool("search_manual", {"query": "gearbox temperature"}); log.append(f"search_manual -> {manual}")
decision = "Gearbox at 82.4C: above 75C derate threshold, below 85C shutdown. Inspect oil cooler and cooling fan."
log.append(f"agent decision -> {decision}")
blocked = tool("draft_work_order", {"turbine_id": "WTG-07", "action": "Inspect oil cooler and cooling fan"})
log.append(f"draft_work_order (no approval) -> {blocked}")
approved = tool("draft_work_order", {"turbine_id": "WTG-07", "action": "Inspect oil cooler and cooling fan", "approved": True})
log.append(f"draft_work_order (approved) -> {approved}")
proc.terminate()
out = os.path.dirname(os.path.abspath(__file__))
open(f"{out}/workflow_log.txt", "w").write("\n".join(log))
checks = {"tools_discovered": len(tools), "manual_cited": "[S1]" in manual,
          "approval_gate_blocked": blocked.startswith("BLOCKED"), "approved_executed": approved.startswith("APPROVED")}
json.dump(checks, open(f"{out}/evaluation_results.json", "w"), indent=2)
print("\n".join(log)); print(checks)
