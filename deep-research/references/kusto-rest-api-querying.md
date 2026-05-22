# Kusto REST API Querying from Terminal

Proven pattern for querying Azure Data Explorer (Kusto) databases directly from terminal/scripts, bypassing the Azure Data Explorer web UI (which has VPN dialogs, trust dialogs, virtual scrolling issues).

## Token Acquisition

```bash
TOKEN=$(az account get-access-token --resource https://<cluster>.kusto.windows.net --query accessToken -o tsv 2>/dev/null)
```

## Endpoints

| Purpose | Endpoint | Method |
|---------|----------|--------|
| Data query (v1) | `/v1/rest/query` | POST |
| Data query (v2, streaming) | `/v2/rest/query` | POST |
| Management commands | `/v1/rest/mgmt` | POST |

## Request Format

```bash
curl -s --max-time 400 -X POST "https://<cluster>.kusto.windows.net/v1/rest/query" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json; charset=utf-8" \
  -d '{"db":"<database>","csl":"<KQL>","properties":{"Options":{"servertimeout":"00:05:00"}}}'
```

## Response Parsing (Python)

```python
import json
d = json.load(open('/tmp/result.json'))
cols = [c['ColumnName'] for c in d['Tables'][0]['Columns']]
rows = d['Tables'][0]['Rows']
```

## Reusable Python Helper

```python
import json, subprocess

def kusto_query(query, db="MyDB", cluster="https://mycluster.kusto.windows.net", timeout_min=5):
    token = subprocess.check_output(
        ["az", "account", "get-access-token",
         "--resource", cluster,
         "--query", "accessToken", "-o", "tsv"],
        text=True, stderr=subprocess.DEVNULL
    ).strip()
    body = json.dumps({"db": db, "csl": query,
                        "properties": {"Options": {"servertimeout": f"00:{timeout_min:02d}:00"}}})
    result = subprocess.check_output(
        ["curl", "-s", "--max-time", str(timeout_min*60+30), "-X", "POST",
         f"{cluster}/v1/rest/query",
         "-H", f"Authorization: Bearer {token}",
         "-H", "Content-Type: application/json; charset=utf-8",
         "-d", body],
        text=True, stderr=subprocess.DEVNULL
    )
    return json.loads(result)
```

## Key Options

| Option | Default | Purpose |
|--------|---------|---------|
| `servertimeout` | 4 min | Server-side query timeout (max 1h) |
| `notruncation` | false | Disable result truncation (default 500K rows / 64MB) |
| `results_progressive_enabled` | false | Enable streaming results (v2 only) |

## Pitfalls

- **Large table scans timeout**: Always filter by time range first (`where event_time > ago(1d)`), then expand
- **execute_code timeout**: Default 300s may not be enough for slow Kusto queries. Use `terminal` with explicit `--max-time` for queries >3 minutes
- **Subagent timeout**: 600s subagent timeout is insufficient when each query takes 30-300s and you need 5-10 queries. Run queries directly from parent agent
- **Response errors**: Check for `Exceptions` in the last table of the response — Kusto returns errors inline, not as HTTP errors
- **Token expiry**: Tokens expire after ~1 hour. Re-acquire before each query batch
- **v1/rest/mgmt for management commands**: `.show tables`, `.show table X schema` must use `/v1/rest/mgmt`, not `/v1/rest/query`
- **pipe-to-interpreter approval**: Hermes security will flag `curl | python3` patterns. Write to file first, then parse separately

## Schema Discovery Sequence

1. `.show tables` → list all tables
2. `TableName | getschema` → columns and types
3. `TableName | take 5` → sample data
4. `TableName | where col contains "keyword" | summarize count() by col2` → explore distributions

## Sapphire-specific

- Cluster: `https://bingviznrt.eastus.kusto.windows.net`
- Database: `SapphireNRT`
- Main table: `SapphireTelemetryProd` (50 columns)
- Key columns: `event_name`, `event_data` (JSON), `headers_os`, `headers_market`, `headers_installid`, `headers_dvhashid` (often empty), `event_time`
- Weather mini app ID: `c58cea7ef6e89ca39f9401edb12d241d`
- `headers_dvhashid` can be empty — use `headers_installid` as device identifier
