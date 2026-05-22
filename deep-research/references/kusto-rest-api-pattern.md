# Kusto REST API Query Pattern for Hermes

## When to use
When investigating internal telemetry in Azure Data Explorer (Kusto) databases.
Prefer this over browser-based Azure Data Explorer — the web UI has VPN dialogs,
trust dialogs, and virtual scrolling that break automation.

## Reusable helper (execute_code)

```python
import json, subprocess

def kusto(query, db="SapphireNRT", timeout_min=5):
    token = subprocess.check_output(
        ["az", "account", "get-access-token",
         "--resource", "https://bingviznrt.eastus.kusto.windows.net",
         "--query", "accessToken", "-o", "tsv"],
        text=True, stderr=subprocess.DEVNULL
    ).strip()
    body = json.dumps({
        "db": db, "csl": query,
        "properties": {"Options": {"servertimeout": f"00:{timeout_min:02d}:00"}}
    })
    r = subprocess.check_output(
        ["curl", "-s", "--max-time", str(timeout_min * 60 + 30),
         "-X", "POST",
         "https://bingviznrt.eastus.kusto.windows.net/v1/rest/query",
         "-H", f"Authorization: Bearer {token}",
         "-H", "Content-Type: application/json; charset=utf-8",
         "-d", body],
        text=True, stderr=subprocess.DEVNULL
    )
    d = json.loads(r)
    t = d['Tables'][0]
    cols = [c['ColumnName'] for c in t['Columns']]
    return cols, t['Rows']

# Usage
cols, rows = kusto("MyTable | take 5")
for row in rows:
    print(dict(zip(cols, row)))
```

## Key API details

| Endpoint | Purpose |
|----------|---------|
| POST /v1/rest/query | Data queries (KQL) |
| POST /v1/rest/mgmt | Management commands (.show tables, etc.) |
| POST /v2/rest/query | Data queries with streaming/progressive frames |

- Token: `az account get-access-token --resource <cluster-url>`
- Default timeout: 4 minutes; max 1 hour via `servertimeout` option
- Default truncation: 500,000 rows / 64MB; disable with `notruncation: true`
- Management commands have no v2 endpoint

## Pitfalls

- **Start narrow**: Always filter by `event_time > ago(1d)` first, expand to 7d/30d after
  confirming the query works. Full-table scans on billion-row tables will timeout.
- **execute_code timeout**: Default 300s sandbox timeout may be too short for slow queries.
  For queries >4 minutes, use `terminal` tool with explicit `--max-time` on curl instead.
- **dvhashid may be empty**: For some event types (e.g. DiagnosticWeatherUnit), the
  headers_dvhashid field is empty string. Use headers_installid as device identifier.
- **Subagent delegation doesn't work well**: Each query takes 30-300s; subagent 600s
  timeout is insufficient for multi-query investigation. Run queries in parent session.
- **parse_json + contains hybrid**: For analyzing JSON in event_data, use `parse_json`
  for structured fields but `tostring(...) contains "keyword"` for flexible text search.
  The `case()` function with `contains` is effective for extracting values from
  inconsistently-formatted JSON (e.g. iOS Swift Dictionary vs Android standard JSON).
- **SwiftyJSON reserialization**: iOS responses serialized through SwiftyJSON lose original
  JSON format — dictionaries become `[:]`, strings/numbers may change type. When comparing
  iOS vs Android response data, account for format differences in KQL matching.

## Cluster reference (Sapphire)

- Cluster: https://bingviznrt.eastus.kusto.windows.net
- Database: SapphireNRT
- Main table: SapphireTelemetryProd (50 columns)
- Key columns: event_name, event_data (JSON), headers_os, headers_market,
  headers_clientversion, headers_installid, headers_miniapp, event_time
- Weather mini app ID: c58cea7ef6e89ca39f9401edb12d241d
