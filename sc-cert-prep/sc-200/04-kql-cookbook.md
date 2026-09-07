# KQL Cookbook — From Zero to SC-200 Ready

You will not write long queries on the exam. You will **read** them, **complete** them, and **debug**
them. This file teaches exactly that much KQL, in the order it becomes useful.

---

## 1. The shape of every KQL query

```kusto
TableName                       // 1. Start with a table
| where <filter>                // 2. Filter EARLY — always, for performance
| extend <newColumn> = ...      // 3. Compute
| summarize <agg> by <keys>     // 4. Aggregate
| project <columns>             // 5. Choose columns
| order by <column> desc        // 6. Sort
| take 10                       // 7. Limit
```

Data flows **left to right, top to bottom**, through the pipe `|`. Each operator receives the previous
operator's output.

**The one performance rule the exam cares about:** filter on **time first**, then other filters, then
aggregate. `| where Timestamp > ago(7d)` should almost always be your first pipe.

---

## 2. Filtering — `where`

```kusto
DeviceProcessEvents
| where Timestamp > ago(24h)                       // time
| where DeviceName == "LAPTOP-J5"                  // case-SENSITIVE equality
| where FileName =~ "powershell.exe"               // case-INsensitive equality
| where ProcessCommandLine contains "invoke"       // substring, case-insensitive, SLOW
| where ProcessCommandLine has "invoke"            // whole-TERM match, case-insensitive, FAST
| where FileName in~ ("cmd.exe", "powershell.exe") // in a list, case-insensitive
| where FileName !in~ ("explorer.exe")             // not in a list
| where AccountName startswith "svc-"
| where FolderPath endswith ".tmp"
| where ProcessCommandLine matches regex @"-e[nc]*\s+[A-Za-z0-9+/=]{50,}"
| where isnotempty(RemoteIP)
| where isnull(AccountSid)
```

### The operator table you must memorise

| Operator | Meaning | Case | Speed |
|---|---|---|---|
| `==` / `!=` | Exact equality | **Sensitive** | Fastest |
| `=~` / `!~` | Exact equality | Insensitive | Fast |
| `has` / `!has` | Whole **term** (word) match | Insensitive | **Fast — prefer this** |
| `contains` / `!contains` | Any **substring** | Insensitive | Slow |
| `startswith` / `endswith` | Prefix / suffix | Insensitive | Medium |
| `has_any` / `has_all` | Any/all terms from a list | Insensitive | Fast |
| `in` / `in~` | Value in a list | Sensitive / insensitive | Fast |
| `matches regex` | Regular expression | — | Slowest |

> **`has` vs `contains` is a guaranteed exam question.** `has` matches whole terms delimited by
> non-alphanumerics: `"C:\temp\evil.exe" has "evil"` → **true**; `"malevolent" has "evil"` → **false**.
> `contains` matches any substring, so `"malevolent" contains "evil"` → **true**. `has` is much faster
> because it uses the term index. Use `contains` only when you genuinely need a partial word.

Add `case_sensitive=true` variants exist (`contains_cs`, `has_cs`, `startswith_cs`).

---

## 3. Shaping columns — `project`, `extend`

```kusto
SigninLogs
| project TimeGenerated, UserPrincipalName, IPAddress, ResultType   // keep only these, in this order
| project-away IPAddress                                            // drop specific columns
| project-keep TimeGenerated, UserPrincipalName                     // keep by name/pattern
| project-rename User = UserPrincipalName                           // rename
| extend IsFailure = ResultType != 0                                // ADD a computed column
| extend Country = tostring(LocationDetails.countryOrRegion)         // parse dynamic (JSON) fields
```

`project` **replaces** the column set; `extend` **adds** to it. Choosing `project` when you needed
`extend` (and thereby dropping a column a later operator needs) is the classic "debug this query" item.

---

## 4. Aggregating — `summarize`

```kusto
SigninLogs
| where TimeGenerated > ago(7d) and ResultType != 0
| summarize FailedAttempts = count(),
            DistinctIPs    = dcount(IPAddress),
            FirstSeen      = min(TimeGenerated),
            LastSeen       = max(TimeGenerated),
            IPs            = make_set(IPAddress, 10)
        by UserPrincipalName
| where FailedAttempts > 20 and DistinctIPs > 5
| order by FailedAttempts desc
```

### Aggregation functions

| Function | Returns |
|---|---|
| `count()` | Number of rows |
| `dcount(col)` | Approximate distinct count — the workhorse for "how many unique users/IPs" |
| `countif(predicate)` | Conditional count |
| `sum()` / `avg()` / `min()` / `max()` | Numeric aggregates |
| `make_set(col, limit)` | Deduplicated array of values |
| `make_list(col, limit)` | Array preserving duplicates and order |
| `arg_max(TimeColumn, *)` | The **entire row** with the maximum value — "the latest record per user" |
| `arg_min(TimeColumn, *)` | The entire row with the minimum value |
| `percentile(col, 95)` | Percentiles |

> `arg_max(Timestamp, *)` is worth knowing specifically: `| summarize arg_max(Timestamp, *) by DeviceId`
> gives you the most recent full row per device — the standard way to get current state from an event table.

### Time bucketing with `bin()`
```kusto
DeviceNetworkEvents
| where Timestamp > ago(1d)
| summarize Connections = count() by bin(Timestamp, 1h), DeviceName
| render timechart
```
`bin(Timestamp, 1h)` rounds each timestamp down to the hour, which is how you build time series.
`bin()` and `floor()` are equivalent here.

---

## 5. Joining data

```kusto
// Which failed-sign-in users also ran PowerShell?
SigninLogs
| where TimeGenerated > ago(1d) and ResultType != 0
| summarize Failures = count() by UserPrincipalName
| join kind=inner (
    DeviceProcessEvents
    | where Timestamp > ago(1d)
    | where FileName =~ "powershell.exe"
    | summarize Runs = count() by UserPrincipalName = AccountUpn
) on UserPrincipalName
| project UserPrincipalName, Failures, Runs
```

### Join kinds

| Kind | Returns |
|---|---|
| `inner` | Rows matching on both sides (all matching combinations) |
| `innerunique` | **The default.** Deduplicates the *left* side keys first — surprises people |
| `leftouter` | All left rows, plus matches from the right |
| `rightouter` / `fullouter` | The mirrored / combined equivalents |
| `leftanti` | Left rows with **no** match on the right — "what's new / what's missing" |
| `rightanti` | Right rows with no match on the left |
| `leftsemi` | Left rows that have a match, left columns only |

> **`leftanti` is the hunting join.** "Which devices did *not* report in?", "which processes appeared
> today that weren't seen in the last 30 days?" — those are all leftanti.

```kusto
// New processes today that never appeared in the previous 30 days
let baseline = DeviceProcessEvents
    | where Timestamp between (ago(30d) .. ago(1d))
    | distinct FileName;
DeviceProcessEvents
| where Timestamp > ago(1d)
| distinct FileName, DeviceName
| join kind=leftanti baseline on FileName
```

**Performance rule:** put the **smaller table on the left** of a join. The exam has asked this.

### `union` — stack tables instead of joining
```kusto
union DeviceProcessEvents, DeviceNetworkEvents
| where Timestamp > ago(1h)
| where DeviceName == "LAPTOP-J5"
| project Timestamp, Table = $table, DeviceName, FileName, RemoteIP
| order by Timestamp asc
```
`union` combines **rows** (needs no common key); `join` combines **columns** on a key.
`union withsource=SourceTable Device*` unions every table matching a wildcard and records which.

---

## 6. Variables and reuse — `let`

```kusto
let lookback   = 7d;
let suspicious = dynamic(["mimikatz.exe","psexec.exe","procdump.exe"]);
let vips       = _GetWatchlist('VIPUsers') | project SearchKey;
DeviceProcessEvents
| where Timestamp > ago(lookback)
| where FileName has_any (suspicious)
| where AccountUpn in (vips)
| project Timestamp, DeviceName, AccountUpn, FileName, ProcessCommandLine
```
`let` statements go **at the top**, each ending with a semicolon. They can hold scalars, lists, or
whole subqueries.

---

## 7. Time functions

```kusto
ago(7d)                                     // 7 days ago
now()
startofday(now()), startofweek(now()), startofmonth(now())
Timestamp between (datetime(2026-01-01) .. datetime(2026-01-31))
datetime_diff('minute', EndTime, StartTime) // integer difference in named units
Timestamp + 1h                              // arithmetic
format_datetime(Timestamp, 'yyyy-MM-dd HH:mm')
```
Duration literals: `1m` minute, `1h` hour, `1d` day. (Careful: `1m` is minutes, not months.)

---

## 8. Working with dynamic (JSON) columns

Many security tables store detail in a `dynamic` column (`AdditionalFields`, `LocationDetails`,
`DeviceDetail`, `Entities`).

```kusto
SigninLogs
| extend City    = tostring(LocationDetails.city),
         Country = tostring(LocationDetails.countryOrRegion),
         OS      = tostring(DeviceDetail.operatingSystem),
         Browser = tostring(DeviceDetail.browser)
| extend Failure = parse_json(Status).errorCode
```
**Always cast** with `tostring()`, `toint()`, `todatetime()` — comparisons against uncast dynamic
values behave unexpectedly.

**`mv-expand`** turns an array into one row per element:
```kusto
SecurityAlert
| extend Ents = parse_json(Entities)
| mv-expand Ents
| extend EntityType = tostring(Ents.Type), EntityName = tostring(Ents.HostName)
```
`mv-apply` is `mv-expand` plus a sub-pipeline applied to each expansion (used in the beaconing query).

---

## 9. Window functions — `prev()`, `next()`, `row_number()`

These require an explicit `order by` first, and are how you compare a row to its neighbours.

```kusto
SigninLogs
| where ResultType == 0
| project TimeGenerated, UserPrincipalName, Country = tostring(LocationDetails.countryOrRegion)
| order by UserPrincipalName asc, TimeGenerated asc
| extend PrevCountry = prev(Country), PrevUser = prev(UserPrincipalName)
| where UserPrincipalName == PrevUser and Country != PrevCountry
```
`serialize` is required before window functions if the previous operator didn't already serialise
(`order by` does).

---

## 10. Anomaly detection built into KQL

```kusto
// Time-series anomaly detection on outbound bytes per device
DeviceNetworkEvents
| where Timestamp > ago(14d)
| make-series TotalBytes = sum(todouble(1)) default=0
        on Timestamp from ago(14d) to now() step 1h by DeviceName
| extend (anomalies, score, baseline) = series_decompose_anomalies(TotalBytes, 2.0)
| mv-expand Timestamp, TotalBytes, anomalies, score
| where toint(anomalies) != 0
```
You will not be asked to write this. You **may** be asked to recognise that `make-series` +
`series_decompose_anomalies` is the KQL way to do baseline/anomaly detection.

---

## 11. Enrichment against a watchlist and TI

```kusto
// Log matches against threat intelligence indicators
let indicators = ThreatIntelligenceIndicator
    | where TimeGenerated > ago(14d) and Active == true and ExpirationDateTime > now()
    | where isnotempty(NetworkIP)
    | project NetworkIP, Description, ConfidenceScore;
DeviceNetworkEvents
| where Timestamp > ago(1d)
| join kind=inner indicators on $left.RemoteIP == $right.NetworkIP
| project Timestamp, DeviceName, RemoteIP, Description, ConfidenceScore
```
Note the `$left` / `$right` syntax for joining columns with **different names**.

---

## 12. Output helpers

```kusto
| take 10                    // arbitrary 10 rows — NOT the "top" 10
| top 10 by Count desc       // sort then take — this is the "top 10"
| distinct DeviceName        // unique values
| count                      // just the row count
| render timechart           // barchart, columnchart, piechart, scatterchart, timechart
| evaluate bag_unpack(Props) // expand a dynamic bag into columns
| parse ProcessCommandLine with * "-user " User " " *   // extract from unstructured text
```
> `take` vs `top`: `take` is a *sample*, not the highest values. Choosing `take` where the question
> says "the 10 most frequent" is wrong.

---

## 13. Ten queries worth memorising for the exam

**1. Failed sign-ins by user (password spray shape)**
```kusto
SigninLogs
| where TimeGenerated > ago(1d) and ResultType != 0
| summarize Attempts = count(), Users = dcount(UserPrincipalName) by IPAddress
| where Users > 10                       // one IP, many users = spray
| order by Users desc
```

**2. Successful sign-in after many failures**
```kusto
let failed = SigninLogs | where TimeGenerated > ago(1d) and ResultType != 0
    | summarize Failures = count() by UserPrincipalName, IPAddress
    | where Failures > 10;
SigninLogs
| where TimeGenerated > ago(1d) and ResultType == 0
| join kind=inner failed on UserPrincipalName, IPAddress
| project TimeGenerated, UserPrincipalName, IPAddress, Failures
```

**3. Process tree around a suspicious process**
```kusto
DeviceProcessEvents
| where Timestamp > ago(1d) and DeviceName == "LAPTOP-J5"
| project Timestamp, FileName, ProcessCommandLine,
          Parent = InitiatingProcessFileName, ParentCmd = InitiatingProcessCommandLine
| order by Timestamp asc
```

**4. Emails with a given attachment hash and who clicked**
```kusto
EmailAttachmentInfo
| where Timestamp > ago(7d) and SHA256 == "<hash>"
| join kind=inner (EmailEvents | where Timestamp > ago(7d)) on NetworkMessageId
| project Timestamp, SenderFromAddress, RecipientEmailAddress, Subject, DeliveryAction, DeliveryLocation
```

**5. Devices that stopped reporting**
```kusto
Heartbeat
| where TimeGenerated > ago(7d)
| summarize LastSeen = max(TimeGenerated) by Computer
| where LastSeen < ago(24h)
```

**6. Privileged role assignments in Entra ID**
```kusto
AuditLogs
| where TimeGenerated > ago(30d)
| where OperationName has "Add member to role"
| extend Target = tostring(TargetResources[0].userPrincipalName),
         Role   = tostring(TargetResources[0].modifiedProperties[1].newValue)
| project TimeGenerated, InitiatedBy, Target, Role
```

**7. Azure resource deletions**
```kusto
AzureActivity
| where TimeGenerated > ago(7d)
| where OperationNameValue endswith "/delete" and ActivityStatusValue == "Success"
| project TimeGenerated, Caller, OperationNameValue, ResourceGroup, _ResourceId
```

**8. Top data egress by device**
```kusto
DeviceNetworkEvents
| where Timestamp > ago(1d) and RemoteIPType == "Public"
| summarize Connections = count(), Destinations = dcount(RemoteIP) by DeviceName
| top 10 by Connections desc
```

**9. Alerts by MITRE tactic**
```kusto
SecurityAlert
| where TimeGenerated > ago(30d)
| mv-expand Tactic = todynamic(Tactics)
| summarize Alerts = count() by tostring(Tactic), AlertSeverity
| render barchart
```

**10. Anything touching a high-value asset**
```kusto
let hva = _GetWatchlist('HighValueAssets') | project SearchKey;
union DeviceLogonEvents, DeviceProcessEvents
| where Timestamp > ago(1d) and DeviceName in (hva)
| summarize Events = count() by DeviceName, AccountName, Table = $table
```

---

## 14. The five KQL mistakes the exam tests

1. **`contains` where `has` was correct** — slower, and matches inside words.
2. **`project` before an operator that needed a dropped column.** Order matters.
3. **`take` instead of `top`** when the question says "most frequent" or "highest".
4. **Wrong join kind** — `inner` where `leftanti` was needed to find *absence*.
5. **Forgetting `tostring()`** on a dynamic field before comparing it.

And the sixth, which is really a knowledge gap rather than syntax: **querying the wrong table.**
Re-read the table list in [`03-threat-hunting.md`](03-threat-hunting.md#21-the-tables-you-must-know-cold)
until the mapping from "kind of event" to "table name" is instant.

---

## 15. Practise environment

- **Sentinel Training Lab** solution in Content Hub — a workspace pre-loaded with realistic data
  (free apart from ingestion, and small).
- **Defender XDR advanced hunting demo tenant**: https://aka.ms/mtpdemo (no infrastructure needed).
- **KQL playground**: `https://help.kusto.windows.net` — a public cluster with sample data for pure
  syntax practice.
- **Must Learn KQL** — a free community series that maps closely to what SC-200 tests.

Next: [Cheat sheet](05-cheatsheet.md) · [Practice questions](practice/)
