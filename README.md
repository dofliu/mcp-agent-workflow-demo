# MCP Agent Workflow Demo — Human-Approval Gate

Connect LLMs to manuals, sensor systems and work orders through the
Model Context Protocol (MCP), with a human-approval gate before any
action is executed.

## Demo workflow

1. `get_sensor_status` — WTG-07 gearbox at 82.4°C, derated
2. `search_manual` — cites [S1]: derate above 75°C, shut down above 85°C
3. Agent decision — inspect oil cooler and cooling fan
4. `draft_work_order` — **BLOCKED** until a human approves
5. After approval — work order created

## Run it

```bash
python3 workflow_demo.py
```

`mcp_server.py` is a minimal MCP server over stdio (JSON-RPC 2.0:
`initialize`, `tools/list`, `tools/call`). Read-only tools run freely;
actions wait for a human.

## Notes

All data is fictional. Client deployments connect real APIs with
permissions and audit logs.
