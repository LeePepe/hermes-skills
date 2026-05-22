# Internal Telemetry Investigation Pattern

Proven pattern from a Sapphire WeatherV3 preference bug investigation (2026-05). Applies to any client-server state inconsistency investigation via telemetry databases.

## Phase Sequence

### Phase 1: Schema Discovery
- List all tables → identify the primary telemetry table
- Get column schema (`getschema`) → find key columns (event_name, event_data, device ID, timestamps)
- **Pitfall**: device ID fields may be empty (e.g. dvhashid=""). Always check early and find an alternative (installid, userId).

### Phase 2: Event Landscape
- Aggregate event counts by event_name with keyword filters
- Sample 3-5 records from each relevant event to understand event_data JSON structure
- **Key**: look for events that log both local state AND server response in one record — these are gold for inconsistency analysis

### Phase 3: Distribution Analysis
- Break down by platform (iOS/Android), version, market, unitSource, etc.
- Look for asymmetries (e.g. "this event exists on Android but not iOS")
- Check sampling rates in code — observed counts may be 10x or 100x understated

### Phase 4: Anomaly Detection (Hypothesis Testing)
Pattern: form hypothesis → write KQL → interpret → form next hypothesis

Example investigation chain:
1. "Are user preferences being overwritten?" → Query same-device timeline for unitSource changes
2. "Is it version-related?" → Group regression devices by clientversion
3. "Is MSN profile in sync?" → Find sync events, compare local vs server fields
4. "Why is iOS different from Android?" → Compare same metric by platform
5. "Is it all users or some?" → Check if "always mismatch" vs "sometimes mismatch" (timing-dependent)
6. "Is the write failing or the read stale?" → Look at per-device chronological sequences

### Phase 5: Root Cause Confirmation
- Cross-validate telemetry findings against source code
- Trace the full data flow: JS → native bridge → HTTP → server → response → bridge → JS → telemetry
- Look for caching layers that could return stale data

## Kusto REST API Query Template

```bash
TOKEN=$(az account get-access-token --resource https://{cluster}.kusto.windows.net --query accessToken -o tsv 2>/dev/null)
curl -s --max-time 400 -X POST "https://{cluster}.kusto.windows.net/v1/rest/query" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json; charset=utf-8" \
  -d '{"db":"{database}","csl":"{KQL}","properties":{"Options":{"servertimeout":"00:05:00"}}}'
```

Key endpoints:
- `/v1/rest/query` — data queries (KQL)
- `/v1/rest/mgmt` — management commands (.show tables, .show table X schema)
- `/v2/rest/query` — streaming/progressive results for large datasets

Parse results: `.Tables[0].Columns` for column names, `.Tables[0].Rows` for data rows.

## Pitfalls

- **execute_code timeout**: Default 300s. Kusto queries on billion-row tables can take 1-5 min each. Use terminal with explicit --max-time instead for long queries.
- **Full-table string search**: `where tostring(event_data) contains "X"` on large tables will timeout. Always add time filter first (`where event_time > ago(1d)`).
- **Subagent timeout**: 600s is not enough for sequential Kusto queries. Run directly from parent session.
- **Azure Data Explorer web UI**: Has VPN dialogs, trust dialogs, virtual scrolling that breaks automation. Always prefer REST API.
- **SwiftyJSON / iOS serialization**: iOS bridge layers may convert JSON to Swift Dictionary `.description` format (`["key": value]` instead of `{"key":"value"}`), causing apparent but cosmetic telemetry differences between platforms.

## Key Insight: Notification vs In-App Unit Mismatch

A common pattern for client-server preference bugs:
- **Server-generated content** (push notifications, emails) uses the server-stored preference
- **Client-rendered content** (in-app UI) uses the local preference
- If these diverge, users see different units/formats in notifications vs the app
- Root cause is usually: local preference never synced to server, or sync failed silently, or server has a different default than client
