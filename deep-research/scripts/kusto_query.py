#!/usr/bin/env python3
"""Reusable Kusto REST API query helper.

Usage:
    python3 kusto_query.py <cluster_url> <database> '<KQL>'
    python3 kusto_query.py https://bingviznrt.eastus.kusto.windows.net SapphireNRT 'T | take 5'

Requires: az CLI logged in. Gets token via `az account get-access-token`.
Output: prints rows as formatted text. Use --json for raw JSON output.
"""
import json, subprocess, sys

def kusto_query(cluster, db, query, timeout_min=5):
    token = subprocess.check_output(
        ["az", "account", "get-access-token",
         "--resource", cluster,
         "--query", "accessToken", "-o", "tsv"],
        text=True, stderr=subprocess.DEVNULL
    ).strip()
    body = json.dumps({
        "db": db, "csl": query,
        "properties": {"Options": {"servertimeout": f"00:{timeout_min:02d}:00"}}
    })
    result = subprocess.check_output(
        ["curl", "-s", "--max-time", str(timeout_min * 60 + 30),
         "-X", "POST", f"{cluster}/v1/rest/query",
         "-H", f"Authorization: Bearer {token}",
         "-H", "Content-Type: application/json; charset=utf-8",
         "-d", body],
        text=True, stderr=subprocess.DEVNULL
    )
    d = json.loads(result)
    t = d['Tables'][0]
    cols = [c['ColumnName'] for c in t['Columns']]
    return cols, t['Rows']

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    cluster, db, query = sys.argv[1], sys.argv[2], sys.argv[3]
    raw_json = "--json" in sys.argv
    timeout = int(sys.argv[sys.argv.index("--timeout") + 1]) if "--timeout" in sys.argv else 5
    cols, rows = kusto_query(cluster, db, query, timeout)
    if raw_json:
        print(json.dumps({"columns": cols, "rows": rows}, ensure_ascii=False, indent=2))
    else:
        print(" | ".join(cols))
        print("-" * (len(" | ".join(cols))))
        for row in rows:
            print(" | ".join(str(v) for v in row))
        print(f"\n({len(rows)} rows)")
