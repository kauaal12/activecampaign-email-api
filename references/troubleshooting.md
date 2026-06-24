# Troubleshooting

Consolidated error reference across API, HTML, image upload, and scheduling.
When something goes wrong, grep this file before retrying.

## Table of contents

1. [API errors](#1-api-errors)
2. [Message creation errors](#2-message-creation-errors)
3. [Campaign creation errors](#3-campaign-creation-errors)
4. [Preheader and config errors](#4-preheader-and-config-errors)
5. [Scheduling errors](#5-scheduling-errors)
6. [Image upload errors](#6-image-upload-errors)
7. [HTML rendering errors](#7-html-rendering-errors)
8. [Account-specific issues](#8-account-specific-issues)
9. [Quick diagnostic commands](#9-quick-diagnostic-commands)

---

## 1. API errors

### 403 Forbidden on v1 POST

**Symptom:** any `POST /admin/api.php?api_action=...` returns 403, often with a
Cloudflare challenge page in the body.

**Cause:** `api_key` in the POST body triggers the Cloudflare filter introduced
March 2026.

**Fix:** move the key to the `Api-Token` header and remove `api_key` from the
body entirely. See `references/api-reference.md` section 1 for the corrected
shape.

```bash
# WRONG (post-March 2026)
curl -X POST "$API_URL/admin/api.php" \
  --data-urlencode "api_key=$API_KEY" \
  --data-urlencode "api_action=message_add" \
  ...

# RIGHT
curl -X POST "$API_URL/admin/api.php?api_action=message_add&api_output=json" \
  -H "Api-Token: $API_KEY" \
  ...
```

### 401 Unauthorized on v3

**Cause:** `Api-Token` header missing, misspelled (`API-Token`, `ApiToken`, etc.),
or the key itself is wrong.

**Fix:** copy the key fresh from AC UI → Settings → Developer. Header name is
exactly `Api-Token` (one dash, camelCase on the "Api" part).

### 405 Method Not Allowed

| Endpoint | Why | What to use |
|----------|-----|-------------|
| `POST /api/3/campaigns` | Plural form isn't a POST target | `POST /api/3/campaign` (singular) or v1 `campaign_create` |
| `DELETE /api/3/campaigns/{id}` | Not supported on v3 | v1 `campaign_delete` |
| `PUT /api/3/campaigns` | No bulk PUT | `PUT /api/3/campaigns/{id}/edit` per campaign |

### 400 Bad Request on `PUT /campaigns/{id}/edit`

**Cause:** `id` or `status` present in the body.

**Fix:** remove them. v3 campaign edit only accepts the fields listed in
`references/api-reference.md` section 4.

### Rate limit (429 or silent throttling)

**Symptom:** calls start returning `{"result_code": 0}` mid-loop, or v3
responses are empty.

**Cause:** exceeded 5 req/sec.

**Fix:** insert 200–250 ms `sleep` between calls. The bulk loop in
`references/api-reference.md` section 12 has this baked in.

### Pendo / CORS in browser

**Symptom:** fetch from a Chrome tab returns a CORS error.

**Cause:** tab is on `activehosted.com`. Pendo intercepts requests there.

**Fix:** navigate the tab to `https://{subdomain}.api-us1.com/admin/api.php?api_action=list_list&api_output=json&ids=all&api_key={API_KEY}`
first. Once that JSON renders, fetch works. Or run from terminal (preferred in
Claude Code).

---

## 2. Message creation errors

### HTML arrives as plain text

**Cause:** `htmlconstructor=editor` missing from the POST body.

**Fix:** always include `htmlconstructor=editor` in `message_add` / `message_edit`.

### Preheader field set but doesn't appear in inbox preview

**Cause:** preheader was set via v1 `message_add` — that field is silently
ignored.

**Fix:** after `message_add`, call v3 `PUT /api/3/messages/{id}` with
`{"message":{"preheader_text":"..."}}`. See `references/api-reference.md`
section 5.

### Shell escaping breaks the HTML

**Symptom:** message is created but the HTML has broken quotes, collapsed
whitespace, or stripped tags.

**Cause:** inline HTML in a shell variable gets mangled.

**Fix:** use `--data-urlencode "html@/path/to/file.html"` to read from a file
instead of inlining. Always write the HTML to `/tmp/email.html` first.

### Message uses default from-name instead of the one passed

**Cause:** `fromname` / `fromemail` sent but the account requires the address to
be verified first.

**Fix:** check `GET /api/3/addresses` for verified addresses. If the one you
want isn't there, it has to be added and verified in the UI. AC silently falls
back to the default.

---

## 3. Campaign creation errors

### Campaign created but doesn't appear in the campaigns tab

**Cause:** `seriesid` was set. Campaigns with `seriesid` are automation-bound
and appear inside the automation, NOT in the campaigns tab.

**Fix:** if you wanted a pontual, delete the campaign (v1 `campaign_delete`)
and recreate without `seriesid`.

### Automation-bound campaign appears as a draft in the campaigns tab

**Cause:** `seriesid` was wrong (invalid ID or typo) or missing. The campaign
fell back to a standalone draft.

**Fix:** verify the automation ID via `GET /api/3/automations?search=...`,
delete the draft, recreate with the correct `seriesid`.

### Campaign sent immediately instead of at the scheduled time

**Cause:** `sdate` was in the past, or `status=1` was set without `sdate`.

**Fix (prevention):**
- Always parse `sdate` as a datetime before the POST. Verify it's in the future.
- If you only want to create a draft, use `status=0` and don't set `sdate`. Schedule later via UI or delete + recreate.

**Fix (damage control):**
- If the send already went out, no recovery is possible.
- Immediately check `campaign_report_totals` to see how many were delivered.
- Communicate with the user before any further sends to the same list.

### `campaign_edit` returns "Sem autorização"

**Cause:** v1 `campaign_edit` is broken on most API keys across most accounts.
Not your fault.

**Fix:** edit via v3 `PUT /campaigns/{id}/edit`, or delete + recreate.

---

## 4. Preheader and config errors

### Preheader appears in inbox but is cut off or wrong

**Cause:** preheader text too long (over ~100 chars) or contains merge tags
that didn't resolve.

**Fix:** keep preheader under 100 characters. Don't use merge tags the AC
account doesn't have.

### `addressId` doesn't persist

**Symptom:** PUT succeeds but GET shows the old address.

**Cause:** known v3 bug on some accounts.

**Fix:** PUT a second time. If still not persisting, set it via the UI
(campaign detail page → "Informações do remetente"). This usually unsticks the
API.

### `listIds` PUT succeeds but only one list is active

**Cause:** array was sent as a string (`"1,2,3"`) instead of actual array
(`[1, 2, 3]`).

**Fix:** use JSON array syntax. In bash with `jq`:

```bash
curl -X PUT "$API_URL/api/3/campaigns/$CID/edit" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"listIds": [1, 2, 3]}'
```

---

## 5. Scheduling errors

### Campaign sent immediately

See section 3. `status=1` + missing or past `sdate` is the cause 99% of the
time.

### Time zone confusion

**Cause:** `sdate` format is `YYYY-MM-DD HH:MM:SS` with no timezone suffix, and
AC interprets it in the account's configured timezone. For Brazilian accounts
that's usually BRT (-03:00).

**Fix:** always write `sdate` in the account's display timezone. If the user
says "9h da manhã", that's `YYYY-MM-DD 09:00:00` in BRT — don't convert to UTC.

### `scheduledDate` shows a different time than `sdate`

**Cause:** the two fields are independent. `scheduledDate` is v3's informational
field; `sdate` is the authoritative v1 field that controls send timing.

**Fix:** trust `sdate`. Ignore `scheduledDate` discrepancies. If you need them
aligned for display purposes, PUT `scheduledDate` via v3 to match.

### UI cronograma "Definir cronograma" button greyed out

**Cause:** one of the three fields (date, hour, minutes) is empty or invalid.

**Fix:** re-check each. The minutes dropdown sometimes opens scrolled to the
current value and the click registers on the wrong option — verify the minutes
field shows the intended value before clicking confirm.

### Campaign "agendada" but doesn't send at the scheduled time

**Cause (rare):** AC queue backup or account-level sending limit hit.

**Fix:** check the account's sending status in AC UI → Reports → Deliverability.
If the account is rate-limited, contact AC support — nothing to do from the API.

---

## 6. Image upload errors

### Fetch from Drive returns empty blob

**Cause:** file not shared publicly.

**Fix:** ask the user to set Drive sharing to "anyone with the link can view".
Then retry.

### CORS error on `lh3.googleusercontent.com`

**Cause:** referrer policy blocks the fetch from some Chrome configurations.

**Fix:** use `https://drive.google.com/uc?export=view&id={FILE_ID}` instead.

### Upload runs but image doesn't appear in Content Manager grid

**Cause:** the `change` event didn't fire (event listener missing or page still
loading), or the file input selector didn't match.

**Fix:**
1. Refresh the Content Manager page, wait for "Adicionar um arquivo" to appear.
2. Verify `document.querySelector('input[type="file"]#file')` returns a node.
3. Retry the upload script.

### "Ocorreu um erro" message in Content Manager after upload

**Cause:** AC UI bug — sometimes triggered by uploading multiple files in quick
succession.

**Fix:** click "Conteúdo" in the sidebar to reload the manager. Previous uploads
usually completed despite the error; verify by scrolling the grid.

### Image >5 MB rejected

**Cause:** Content Manager size limit.

**Fix:** compress before upload. Quick CLI compress:

```bash
# PNG
pngquant --quality=65-85 --force --output /tmp/out.png /tmp/in.png

# JPEG
convert /tmp/in.jpg -quality 78 /tmp/out.jpg

# Resize to max 1220px wide while compressing
convert /tmp/in.png -resize 1220x -quality 85 /tmp/out.jpg
```

### Image renders in preview but appears broken in sent email

**Cause:** the src URL isn't AC-hosted. Most likely still a Drive link that was
never replaced.

**Fix:** verify the `src` starts with `{subdomain}.activehosted.com/content/` or
`{subdomain}.img-us3.com/`. If not, re-upload and replace.

---

## 7. HTML rendering errors

### Layout collapses in Outlook

**Cause:** missing MSO conditional comments, or tables without `role="none"` /
`role="presentation"`.

**Fix:** use the boilerplate from `references/html-templates.md` section 1
exactly. Don't remove the MSO blocks even if they look redundant.

### Buttons disappear in Outlook

**Cause:** `<a class="es-button">` alone renders as a plain link in Outlook.
The button needs the MSO `v:roundrect` conditional block.

**Fix:** use the full button pattern from `references/html-templates.md`
section 3.

### Mobile layout breaks

**Cause:** missing `@media max-width:600px` block, or tables with hardcoded
widths in px.

**Fix:** ensure the `@media` block from the boilerplate is present. All inner
tables should use `width:100%` or rely on the adapt classes.

### Gmail clips the email

**Cause:** HTML exceeds 102 KB.

**Fix:** check size with `wc -c /tmp/email.html`. Under 100 KB target. Strip
unused CSS, collapse whitespace, replace inline duplicates with classes when
possible.

### Colors look different across clients

**Cause:** CSS shorthand or non-standard color names.

**Fix:** always use full hex codes (`#004CFF`, not `blue`). Write properties in
full (`padding-top: 10px`, not `padding: 10px 0 0 0`).

---

## 8. Account-specific issues

### youraccount — v1 POST returns 403 regardless

Even with the March 2026 header fix. This account's Cloudflare config is
stricter than most.

**Workarounds:**
1. Use v3 `POST /api/3/campaign` for bare campaign creation.
2. Link messages via v1 `campaign_create` executed from a Chrome tab already on `youraccount.api-us1.com` (session cookies help).
3. Configure via v3 PUT as normal (v3 is unaffected).

### youraccount — HubSpot CDN images

Images hosted on HubSpot CDN (`14488732.fs1.hubspotusercontent-na1.net`) are
kept as external URLs in this account. Don't re-upload to AC. Confirmed
working exception.

### Accounts with strict sender verification

Some accounts require all from-addresses to be verified before use. If
`message_add` succeeds but the created message uses a different from-address
than specified, check `GET /api/3/addresses` and the verified sender list in
the UI.

---

## 9. Quick diagnostic commands

### Am I hitting the right account?

```bash
curl -s -H "Api-Token: $API_KEY" "$API_URL/api/3/users/me" | jq '{username, email}'
```

### Is my key valid?

```bash
curl -s -H "Api-Token: $API_KEY" "$API_URL/api/3/lists?limit=1" | jq 'if .lists then "OK" else "BAD KEY: " + (.errors // .message // "unknown") end'
```

### What's the most recent campaign look like?

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/campaigns?limit=1&orders%5Bcdate%5D=desc" \
  | jq '.campaigns[0] | {id, name, status, sdate, scheduleddate, seriesid}'
```

### Did my campaign actually schedule?

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=campaign_view&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "id=CAMPAIGN_ID" \
  | jq '{status, sdate}'
```

Look for `status: "1"` and `sdate` in the future.

### What are the current sends in queue?

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/campaigns?filters%5Bstatus%5D=1&limit=20" \
  | jq '.campaigns[] | {id, name, sdate}'
```

Lists scheduled but unsent campaigns. Verify each `sdate` is correct before
walking away.

### Emergency stop on an about-to-send campaign

If you realize within the last few minutes that a campaign is about to send
with wrong content or wrong schedule:

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=campaign_delete&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "id=CAMPAIGN_ID"
```

Delete is the fastest revert. There's no "unschedule" endpoint; delete + recreate
is the idiom.
