# API Reference

Complete set of curl, node, and in-browser JS snippets for every ActiveCampaign
API operation used by this skill. All v1 POST snippets carry `api_key` in the
`Api-Token` header, not the body — this is mandatory since March 2026.

## Table of contents

1. [Setup variables](#1-setup-variables)
2. [Message operations](#2-message-operations)
3. [Campaign operations](#3-campaign-operations)
4. [Campaign configuration (v3)](#4-campaign-configuration-v3)
5. [Preheader](#5-preheader)
6. [Scheduling (sdate)](#6-scheduling-sdate)
7. [Automation operations](#7-automation-operations)
8. [Segment and list lookup](#8-segment-and-list-lookup)
9. [Address lookup](#9-address-lookup)
10. [Deletion](#10-deletion)
11. [Reporting](#11-reporting)
12. [Bulk creation loop](#12-bulk-creation-loop)
13. [In-browser fetch variant](#13-in-browser-fetch-variant)

---

## 1. Setup variables

Every snippet assumes these are defined. In Claude Code, export them in the shell
or pass via environment:

```bash
export API_URL="https://{subdomain}.api-us1.com"
export API_KEY="{api_key_from_settings_developer}"
```

For node/python scripts, read from `process.env` / `os.environ`. Never hardcode
API keys in scripts that might be committed.

---

## 2. Message operations

### 2.1 Create message (v1 — `message_add`)

Creates the email content (HTML, subject, from/reply). Returns `id` (message_id).

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=message_add&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "format=mime" \
  --data-urlencode "subject=Subject line here" \
  --data-urlencode "fromemail=sender@domain.com" \
  --data-urlencode "fromname=Sender Name" \
  --data-urlencode "reply2=reply@domain.com" \
  --data-urlencode "priority=3" \
  --data-urlencode "charset=utf-8" \
  --data-urlencode "encoding=quoted-printable" \
  --data-urlencode "htmlconstructor=editor" \
  --data-urlencode "html@/path/to/email.html" \
  --data-urlencode "p[LIST_ID]=LIST_ID"
```

Returns: `{"id":"20","result_code":1,"result_message":"Message added"}`

**Notes:**
- The `html` value is the full HTML string. Use `--data-urlencode "html@file.html"` to send from a file and avoid shell escaping issues.
- `p[LIST_ID]=LIST_ID` associates the message with a list. The key and value are both the list ID (yes, it's weird).
- `htmlconstructor=editor` is required — omitting it causes AC to treat the HTML as plain text.
- `preheader_text` is silently ignored here. Set it via v3 in step 5.

### 2.2 Edit message HTML (v1 — `message_edit`)

Same shape as `message_add`, with `api_action=message_edit` and `id`:

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=message_edit&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "id=MESSAGE_ID" \
  --data-urlencode "format=mime" \
  --data-urlencode "subject=..." \
  --data-urlencode "html@/path/to/new_email.html" \
  # ... rest same as message_add
```

### 2.3 Get message (v3)

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/messages/MESSAGE_ID" | jq '.message | {id, subject, fromname, fromemail, preheader_text, html_length: (.html|length)}'
```

Useful for detecting client style on first use — pipe `.message.html` to a file
and parse the font-family, color, and button patterns.

### 2.4 List all messages (v3)

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/messages?limit=100" | jq '.messages[] | {id, subject, fromname}'
```

---

## 3. Campaign operations

### 3.1 Create automation-bound campaign (v1 — with `seriesid`)

Email appears INSIDE the automation, not in the campaigns tab.

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=campaign_create&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "type=single" \
  --data-urlencode "name=[AUTO][A01][PRODUCT][ONBOARDING][E01]" \
  --data-urlencode "status=0" \
  --data-urlencode "public=1" \
  --data-urlencode "tracklinks=all" \
  --data-urlencode "trackreads=1" \
  --data-urlencode "p[LIST_ID]=LIST_ID" \
  --data-urlencode "m[MESSAGE_ID]=100" \
  --data-urlencode "seriesid=AUTOMATION_ID"
```

Returns: `{"id":19,"result_code":1,...}`

**Key points:**
- `status=0` is fine here — automation emails aren't scheduled directly, the automation triggers them.
- `m[MESSAGE_ID]=100` means "use this message at 100% split" (required even without A/B testing).
- Omit `sdate` — not applicable.

### 3.2 Create pontual campaign (v1 — with `sdate`, no `seriesid`)

Email appears in the campaigns tab and sends at `sdate`.

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=campaign_create&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "type=single" \
  --data-urlencode "name=[A31][PONTUAL][METEORICO][07/02/2026][10h][E01]" \
  --data-urlencode "status=1" \
  --data-urlencode "public=1" \
  --data-urlencode "tracklinks=all" \
  --data-urlencode "trackreads=1" \
  --data-urlencode "p[LIST_ID]=LIST_ID" \
  --data-urlencode "m[MESSAGE_ID]=100" \
  --data-urlencode "sdate=2026-02-07 10:00:00"
```

**Scheduling invariants:**
- `sdate` is in BRT (account timezone), format `YYYY-MM-DD HH:MM:SS`, NO timezone suffix.
- `status=1` + future `sdate` = scheduled.
- `status=1` + past `sdate` = sends immediately. **This is the #1 cause of accidental blasts.**
- `status=0` with `sdate` set = draft (sdate ignored). Use this pattern only when you'll schedule later via UI.

### 3.3 Create bare campaign (v3 — singular endpoint)

```bash
curl -s -X POST "$API_URL/api/3/campaign" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"type":"single","name":"Campaign Name","canSplitContent":false}'
```

**Warning:** v3-created campaigns don't reliably accept v1 `campaign_edit`. Use
v1 `campaign_create` for anything you'll need to edit afterward. v3 `POST /campaign`
is mainly useful as a workaround for accounts (like `youraccount`)
that block v1 POSTs.

### 3.4 View campaign (v1)

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=campaign_view&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "id=CAMPAIGN_ID"
```

---

## 4. Campaign configuration (v3)

### 4.1 Configure campaign (list, tracking, address)

```bash
curl -s -X PUT "$API_URL/api/3/campaigns/CAMPAIGN_ID/edit" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "listIds": [3],
    "readTrackingEnabled": true,
    "linkTrackingEnabled": true,
    "replyTrackingEnabled": true,
    "publicCampaignArchive": true,
    "googleAnalyticsLinkTrackingEnabled": false,
    "addressId": 2
  }'
```

**Field rules:**
- NEVER include `id` or `status` in the body → returns 400.
- `listIds` accepts an array. For pontuais, the default rule is "all lists in the account" — resolve with `GET /api/3/lists` and pass every id unless the user specifies otherwise.
- `googleAnalyticsLinkTrackingEnabled` MUST be `false`. Standing client rule.
- `addressId` sometimes doesn't persist on first PUT — verify by GETing the campaign after.

### 4.2 Configure with segment

```json
{
  "listIds": [3],
  "segmentId": 15,
  "readTrackingEnabled": true,
  "linkTrackingEnabled": true,
  "replyTrackingEnabled": true,
  "googleAnalyticsLinkTrackingEnabled": false,
  "addressId": 2
}
```

---

## 5. Preheader

v1 `message_add` silently discards `preheader_text`. Must use v3 on the created
message:

```bash
curl -s -X PUT "$API_URL/api/3/messages/MESSAGE_ID" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"message":{"preheader_text":"Sua mensagem de pré-cabeçalho aqui"}}'
```

Verify:

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/messages/MESSAGE_ID" | jq '.message.preheader_text'
```

---

## 6. Scheduling (sdate)

### 6.1 Schedule on creation

Use `sdate` + `status=1` in the v1 `campaign_create` call (section 3.2). This is
the authoritative mechanism for scheduling a send.

### 6.2 v3 `scheduledDate` — informational only

```bash
curl -s -X PUT "$API_URL/api/3/campaigns/CAMPAIGN_ID/edit" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"scheduledDate":"2026-04-01T10:00:00-03:00"}'
```

This updates the `scheduledDate` field in v3's response but does NOT control send
timing. Do not rely on it for scheduling. Set it if you want the v3 API responses
to match the real schedule, but always also set v1 `sdate`.

### 6.3 Reschedule an existing campaign

v1 `campaign_edit` is unreliable on `sdate`. Two working approaches:

- **UI cronograma**: see `references/scheduling-workflow.md` for the full browser-automated flow. Reliable but slow.
- **Delete + recreate**: for automation-bound or unsent pontual campaigns, `campaign_delete` (v1) the old one and recreate with the correct `sdate`. Faster when the user is OK with new campaign IDs.

---

## 7. Automation operations

### 7.1 List automations (v3)

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/automations?limit=100" | jq '.automations[] | {id, name, status}'
```

### 7.2 Search by name (v3)

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/automations?search=ONBOARDING" | jq '.automations[] | {id, name}'
```

---

## 8. Segment and list lookup

### 8.1 List all lists (v3)

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/lists?limit=100" | jq '.lists[] | {id, name}'
```

Get all IDs at once (for the "all lists" default on pontuais):

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/lists?limit=100" | jq '[.lists[].id | tonumber]'
```

### 8.2 List all segments (v3)

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/segments?limit=100" | jq '.segments[] | {id, name}'
```

---

## 9. Address lookup

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/addresses?limit=100" | jq '.addresses[] | {id, company: .company_name, city}'
```

The `addressId` you pass in campaign config must come from this list. Never
invent one or pass a string — AC silently fails and the compliance footer breaks.

---

## 10. Deletion

### 10.1 Delete campaign (v1 only — v3 returns 405)

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=campaign_delete&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "id=CAMPAIGN_ID"
```

### 10.2 Delete message (v3)

```bash
curl -s -X DELETE -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/messages/MESSAGE_ID"
```

Delete the campaign first, then the message. A message tied to a campaign won't
delete cleanly.

---

## 11. Reporting

### 11.1 Campaign totals (v1)

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=campaign_report_totals&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "campaignid=CAMPAIGN_ID"
```

Returns opens, clicks, bounces, unsubscribes, spam complaints.

### 11.2 Campaign links (v3)

For click-level reporting by link:

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/campaigns/CAMPAIGN_ID/links"
```

This is the endpoint used in the AC link tracking compensation project referenced
in past sessions — it exposes per-link click counts without a redirect server.

---

## 12. Bulk creation loop

Canonical pattern for creating a sequence of emails (most common request in this
skill). Python version for clarity; see `scripts/bulk_create.py` for a working
script.

```python
import os
import time
import requests

API_URL = os.environ["AC_API_URL"]       # https://subdomain.api-us1.com
API_KEY = os.environ["AC_API_KEY"]
HEADERS_V3 = {"Api-Token": API_KEY, "Content-Type": "application/json"}
HEADERS_V1 = {"Api-Token": API_KEY, "Content-Type": "application/x-www-form-urlencoded"}

FROM_EMAIL = "sender@domain.com"
FROM_NAME = "Sender Name"
LIST_ID = 3
ADDRESS_ID = 2
AUTOMATION_ID = None   # set to automation id if automação, else None

emails = [
    {
        "name": "[AUTO][A01][PRODUCT][ONBOARDING][E01]",
        "subject": "Subject 1",
        "preheader": "Preheader 1",
        "html_path": "/tmp/email_01.html",
        "sdate": None,   # set "YYYY-MM-DD HH:MM:SS" for pontual
    },
    # ... more emails
]

results = []

for i, email in enumerate(emails):
    try:
        html = open(email["html_path"], "r", encoding="utf-8").read()

        # Step 1: create message
        r = requests.post(
            f"{API_URL}/admin/api.php",
            headers=HEADERS_V1,
            params={"api_action": "message_add", "api_output": "json"},
            data={
                "format": "mime",
                "subject": email["subject"],
                "fromemail": FROM_EMAIL,
                "fromname": FROM_NAME,
                "reply2": FROM_EMAIL,
                "priority": "3",
                "charset": "utf-8",
                "encoding": "quoted-printable",
                "htmlconstructor": "editor",
                "html": html,
                f"p[{LIST_ID}]": str(LIST_ID),
            },
        )
        message_id = r.json()["id"]
        time.sleep(0.25)

        # Step 2: create campaign
        data = {
            "type": "single",
            "name": email["name"],
            "status": "1" if email["sdate"] else "0",
            "public": "1",
            "tracklinks": "all",
            "trackreads": "1",
            f"p[{LIST_ID}]": str(LIST_ID),
            f"m[{message_id}]": "100",
        }
        if AUTOMATION_ID:
            data["seriesid"] = str(AUTOMATION_ID)
        if email["sdate"]:
            data["sdate"] = email["sdate"]

        r = requests.post(
            f"{API_URL}/admin/api.php",
            headers=HEADERS_V1,
            params={"api_action": "campaign_create", "api_output": "json"},
            data=data,
        )
        campaign_id = r.json()["id"]
        time.sleep(0.25)

        # Step 3: configure via v3
        config = {
            "listIds": [int(LIST_ID)],
            "readTrackingEnabled": True,
            "linkTrackingEnabled": True,
            "replyTrackingEnabled": True,
            "publicCampaignArchive": True,
            "googleAnalyticsLinkTrackingEnabled": False,
            "addressId": int(ADDRESS_ID),
        }
        requests.put(
            f"{API_URL}/api/3/campaigns/{campaign_id}/edit",
            headers=HEADERS_V3,
            json=config,
        )
        time.sleep(0.25)

        # Step 4: set preheader
        requests.put(
            f"{API_URL}/api/3/messages/{message_id}",
            headers=HEADERS_V3,
            json={"message": {"preheader_text": email["preheader"]}},
        )
        time.sleep(0.25)

        results.append({
            "email": email["name"],
            "campaign_id": campaign_id,
            "message_id": message_id,
            "status": "OK",
        })
    except Exception as e:
        results.append({
            "email": email["name"],
            "status": "ERROR",
            "error": str(e),
        })

    if i < len(emails) - 1:
        time.sleep(0.3)

for r in results:
    print(r)
```

Rate limit: 5 req/sec. The 250 ms delay between calls inside a single email and
300 ms between emails keeps you well under.

---

## 13. In-browser fetch variant

When running via Claude in Chrome (image upload flow) rather than terminal, the
same calls work as `fetch()` from the account's `api-us1.com` tab. Same header
rules apply.

**Tab MUST be on** `https://{subdomain}.api-us1.com/...` (a page that returned
JSON is ideal). Fetch from `activehosted.com` breaks because Pendo intercepts it.

**Navigation seed URL** (opens a GET that returns JSON):

```
https://{subdomain}.api-us1.com/admin/api.php?api_action=list_list&api_output=json&ids=all&api_key={API_KEY}
```

Once that renders, run fetches:

```javascript
const API_URL = 'https://{subdomain}.api-us1.com';
const API_KEY = '{api_key}';
const headers3 = { 'Api-Token': API_KEY, 'Content-Type': 'application/json' };

// v1 POST (note: Api-Token header, no api_key in body)
const params = new URLSearchParams();
params.append('api_action', 'message_add');
params.append('api_output', 'json');
params.append('format', 'mime');
params.append('subject', 'Subject');
// ... rest of fields, NO api_key
const res = await fetch(`${API_URL}/admin/api.php`, {
  method: 'POST',
  headers: { 'Api-Token': API_KEY, 'Content-Type': 'application/x-www-form-urlencoded' },
  body: params.toString(),
});
const data = await res.json();
```

The `api_action` and `api_output` can go either in the query string or the body.
Keep them in the query string for clarity.
