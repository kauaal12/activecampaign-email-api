---
name: activecampaign-email-api
description: >
  **ActiveCampaign end-to-end email operations — API-FIRST variant (curl/node/python)**:
  creates messages and campaigns
  (automation-bound or standalone), uploads images from Google Drive to AC Content
  Manager, schedules sends, configures tracking, sets preheaders, and runs bulk
  sequences — all via the AC v1+v3 API (curl/node/python) with Chrome browser
  automation for Content Manager and Stripo editor steps. This is the API route;
  if the user wants Link Actions / tag-on-click / the 100% UI flow, use the
  `activecampaign-email-ops` skill instead.
  USE THIS SKILL WHENEVER the user mentions any of: criar email ActiveCampaign,
  subir email AC, programar emails AC, nova campanha, campanha pontual, email de
  automação, subir imagem AC, imagem do Drive pra AC, imagem do doc no email,
  agendar emails, programar cronograma, cronograma ActiveCampaign, tag no botão,
  tag na imagem, revisar emails, configurar CTA, criar mensagem AC, api_action
  message_add, campaign_create, send emails AC, schedule campaign, push automation
  emails, upload from Drive to ActiveCampaign. Also trigger whenever the user
  references a copy document (Google Doc or paste) with headlines/subheadlines and
  asks Claude to "put it into AC" or "build the emails" — even if they don't
  explicitly say "API" or "ActiveCampaign". Do NOT use for general AC contact/tag/
  list management unless it's in service of a campaign being created.
---

# ActiveCampaign Email Operations

Create, configure, schedule, and populate ActiveCampaign emails end-to-end. Covers
messages, campaigns (pontuais and automation-bound), preheaders, tracking, image
upload from Google Drive, and send scheduling.

## Why this skill exists

ActiveCampaign's API is split across two versions (v1 is the legacy `/admin/api.php`
endpoint, v3 is the modern `/api/3/` REST endpoint) and neither alone is enough to
ship a production email. v1 is required for creating messages, linking messages to
campaigns, binding campaigns to automations, and setting real send times. v3 is
required for preheaders, tracking config, and reading message data. Campaigns also
have quirks the docs don't mention: `status=0` means the schedule is ignored,
`status=1` without a future `sdate` sends immediately, and Cloudflare now rejects
v1 POSTs with `api_key` in the body. This skill encodes the pieces that work and
the pieces that don't so every email goes out right the first time.

## Prerequisites

Collect before starting:

- **Account subdomain** — e.g. `youraccount`. Full URL is `https://{subdomain}.api-us1.com`.
- **API key** — AC UI: Settings → Developer. Used in the `Api-Token` header for both v1 and v3.
- **Copy document** — Google Doc, uploaded file, or pasted text containing subject lines, preheaders, body, CTAs, and cronograma (if pontual).
- **Email type** — automação (bound to an existing automation) or pontual (standalone campaign).

If any are missing, ask for them before doing anything else.

## Mandatory validation flow

Follow these steps in order for every session. Skipping steps is the single biggest
source of campaigns that go out wrong or not at all.

### Step 1 — Confirm email type

Ask: **"Esses emails são para automação ou campanha pontual?"**

| Type | Behavior |
|------|----------|
| **Automação** | Campaign is created with `seriesid={automation_id}`. It appears inside the automation, NOT in the campaigns tab. No send scheduling needed — the automation flow triggers it. |
| **Pontual** | Campaign is created without `seriesid`, with `sdate` set to a future datetime. It appears in the campaigns tab and sends at `sdate`. |

### Step 2 — If automação, resolve the automation ID

Ask: **"A automação já existe? Qual o nome ou ID?"**

- If exists, search by name to confirm the ID.
- If it doesn't exist yet, create it first. An email without a valid `seriesid` ends up as a draft in the campaigns tab — not inside the automation.

```bash
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/automations?search=ONBOARDING" | jq '.automations[] | {id, name}'
```

### Step 3 — Segmentation and lists

Ask: **"Qual segmento vai usar? E é para todas as listas ou uma específica?"**

- **Default rule for pontuais**: select ALL lists in the account via `listIds` unless the user specifies otherwise. This matches how past campaigns were configured in accounts like `youraccount` and `anotheraccount`.
- If a segment is used, resolve its ID via `GET /api/3/segments` and pass `segmentId` in the v3 edit call.
- If a specific list is mentioned, resolve its ID via `GET /api/3/lists`.

### Step 4 — Sender and from address

- Fetch available addresses: `GET /api/3/addresses`
- Fetch available from-names/from-emails: inspect any existing message via `GET /api/3/messages/{id}`
- If the account has multiple sender identities, ask which to use. Otherwise default to the one used in the most recent sent campaign.

### Step 5 — Read the copy document and extract

Pull from the copy doc:

- Campaign names (follow the naming convention below)
- Subjects (headline)
- Preheaders (subheadline)
- Body text with inline formatting cues
- CTA button text and URL (ASK if missing — do not invent URLs)
- Images (Google Drive links or embeds — triggers the image workflow in `references/image-workflow.md`)
- Cronograma/schedule dates for pontuais

### Step 6 — Detect client style (first time per account)

Before writing HTML, pull an existing message to match the account's visual style:

```bash
curl -s -H "Api-Token: $API_KEY" "$API_URL/api/3/messages?limit=1" | jq '.messages[0].id'
curl -s -H "Api-Token: $API_KEY" "$API_URL/api/3/messages/{ID}" | jq -r '.message.html' > /tmp/ref.html
```

From the reference HTML extract: font-family, font-size, line-height, link color,
button color, content width. Cache these for the session — see
`references/client-parameters.md` for the known values and how to apply them.

If no existing messages exist, fall back to defaults: helvetica stack, 16px / 24px
line-height, `#004CFF` for links and buttons.

### Step 7 — Check for images FIRST

Before programming any email, identify every image in the copy document and report
them to the user. Then run the image upload flow (see `references/image-workflow.md`)
BEFORE creating the message. Creating a message with empty image placeholders and
filling them in later causes Stripo to mangle the HTML and leaves orphan tags.

### Step 8 — Summary and confirmation

Present a summary table and wait for explicit confirmation before any write calls:

```
Conta: {subdomain}
Tipo: Automação | Pontual
Automação: {name} (ID: {id})       # if automação
Segmento: {name} (ID: {id})        # if any
Lista(s): {names}
Remetente: {from_name} <{from_email}>
Endereço: {address_id} — {company}
Imagens: {count} (status: pending upload | uploaded | N/A)
Emails a criar: {count}
  E01: {name} | subject: {subject} | pre: {preheader} | sdate: {YYYY-MM-DD HH:MM:SS}
  E02: ...
```

Only after explicit confirmation, execute.

### Step 9 — Execute in order

For each email:

1. Build HTML from boilerplate + copy + client params (see `references/html-templates.md`)
2. `message_add` (v1) with HTML → get `message_id`
3. `campaign_create` (v1) with `m[message_id]=100`, `seriesid` if automação, `sdate` + `status=1` if pontual → get `campaign_id`
4. `PUT /api/3/campaigns/{id}/edit` (v3) → set `listIds`, tracking (read/link/reply ON, GA OFF), `addressId`, optional `segmentId`
5. `PUT /api/3/messages/{id}` (v3) → set `preheader_text`
6. Wait 250 ms before the next email

### Step 10 — Report results

Present a results table:

| # | Campaign ID | Message ID | Name | Subject | sdate | Status |
|---|-------------|------------|------|---------|-------|--------|
| 1 | 19 | 20 | [AUTO][A01][PRODUCT][ONBOARDING][E01] | Subject... | — | ✅ |
| 2 | 21 | 22 | [A31][PONTUAL][METEORICO][07/02/2026][10h][E01] | Subject... | 2026-02-07 10:00:00 | ✅ |

---

## Naming convention

Names MUST come from the copy document. If the pattern is unclear, ask.

- **Automação**: `[AUTO][A{NN}][{PRODUCT}][{SEQUENCE}][E{NN}]`
  - Example: `[AUTO][A01][MVE][ONBOARDING][E01]`
- **Pontual**: `[A{NN}][PONTUAL][{PRODUCT}][{DATE}][{TIME}][E{NN}]`
  - Example: `[A31][PONTUAL][METEORICO][07/02/2026][10h][E01]`

Where:
- `A{NN}` — action number from the copy doc
- `{PRODUCT}` — product slug, UPPER_SNAKE_CASE, no accents
- `{SEQUENCE}` — funnel phase (ONBOARDING, RECUPERACAO, REMARKETING, VENDAS, etc.)
- `{DATE}` — DD/MM/YYYY
- `{TIME}` — e.g. `10h`, `14h30`
- `E{NN}` — email number in sequence

The extended convention `[ACTION_CODE][AUTO][PRODUCT_CODE][PHASE][E##]` is used
interchangeably. Phase codes: `[ONB]` onboarding, `[ANT]` anticipation, `[VND]`
sales, `[REC]` recovery, `[UPS]` upsell, `[DWS]` downsell, `[NUT]` nurturing.

---

## Critical API detail: the March 2026 header fix

**This one change breaks almost every old code sample you'll find.**

As of March 2026, Cloudflare in front of `api-us1.com` rejects v1 POST requests
that carry `api_key` in the body — they return 403. The fix is to move the key to
the `Api-Token` header (same header v3 uses) and remove `api_key` from the body
entirely. v1 GETs with `api_key` in the query string still work; only POSTs are
affected. v3 is unaffected.

**Correct v1 POST pattern:**

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=message_add&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "format=mime" \
  --data-urlencode "subject=..." \
  # etc — NO api_key in body
```

Applies to every v1 POST: `message_add`, `message_edit`, `campaign_create`,
`campaign_delete`, `campaign_report_totals`, everything.

See `references/api-reference.md` for the full set of corrected snippets.

---

## Critical scheduling detail: sdate with status=1

Many AC integrations schedule with `status=0` (draft) and expect AC to pick up the
send time from `scheduledDate` (v3). **This does not work.** AC ignores schedule
fields on draft campaigns.

To actually schedule a pontual:

1. Create the campaign with `status=1` (active) AND `sdate={future datetime in BRT, YYYY-MM-DD HH:MM:SS}`
2. Confirm the `sdate` is in the future — if it's in the past, AC sends immediately
3. v3 `scheduledDate` is informational only; it does NOT control send timing

**Never set `status=1` without a verified future `sdate`.** A missing or past
`sdate` with `status=1` triggers an immediate blast to the full selected list.

Detailed scheduling patterns and the browser-based cronograma flow (for campaigns
that need post-creation reschedule) are in `references/scheduling-workflow.md`.

---

## Hard rules — never violate

1. **Never enable Google Analytics link tracking.** `googleAnalyticsLinkTrackingEnabled: false` on every campaign.
2. **Always enable read tracking, link tracking, and reply tracking.**
3. **Always ask about segmentation** — never assume "all contacts".
4. **Always confirm before creating** — the summary table is not optional.
5. **Always use the account's existing `addressId`** — never invent addresses or pass address strings.
6. **Always include the footer** with `%EMAIL%`, `%UNSUBSCRIBELINK%`, `%SENDER-INFO-SINGLELINE%` — required for CAN-SPAM / LGPD compliance.
7. **Never create image-only emails** — spam trigger. Always pair images with text.
8. **Never use JavaScript, iframes, forms, audio, or video** in email HTML.
9. **Keep HTML under 100 KB** — Gmail clips at 102 KB.
10. **Never execute fetch from `activehosted.com`** — Pendo's analytics script breaks CORS. Use `api-us1.com` for in-browser calls, or use curl/node from terminal (preferred in Claude Code).
11. **Never em-dash (—) anywhere in composed content** — copy rule for all written output in this context.
12. **Never fabricate data, numbers, or medical/scientific claims** — use placeholders or ask for sources.

---

## What works and what doesn't (quick reference)

### ✅ Works

| Operation | API | Endpoint |
|-----------|-----|----------|
| Create message | v1 | `POST /admin/api.php` with `api_action=message_add` |
| Edit message HTML | v1 | `POST /admin/api.php` with `api_action=message_edit` |
| Create campaign + link message | v1 | `campaign_create` with `m[msgId]=100` |
| Bind campaign to automation | v1 | `campaign_create` with `seriesid={autoId}` |
| Schedule pontual send | v1 | `campaign_create` with `status=1` + `sdate` |
| Configure list/tracking/address | v3 | `PUT /api/3/campaigns/{id}/edit` |
| Set preheader | v3 | `PUT /api/3/messages/{id}` |
| Read existing message HTML | v3 | `GET /api/3/messages/{id}` |
| List messages | v3 | `GET /api/3/messages?limit=100` |
| Delete campaign | v1 | `campaign_delete` |
| Delete message | v3 | `DELETE /api/3/messages/{id}` |
| List/search automations | v3 | `GET /api/3/automations?search=...` |
| Campaign totals report | v1 | `campaign_report_totals` |
| Create bare campaign (singular) | v3 | `POST /api/3/campaign` (not plural) |

### ❌ Does not work

| Attempt | What happens |
|---------|--------------|
| v1 POST with `api_key` in body | 403 from Cloudflare (post-March 2026) |
| `POST /api/3/campaigns` (plural) | 405 — endpoint is singular `/campaign` |
| `DELETE /api/3/campaigns/{id}` | 405 — must use v1 `campaign_delete` |
| v1 `campaign_edit` on most keys | "Sem autorização" |
| Preheader via v1 `message_add` | field silently ignored |
| `PUT /campaigns/{id}/edit` with `id` or `status` in body | 400 |
| `campaign_send` preview/spamcheck | empty response on tested accounts |
| Fetch from `activehosted.com` | Pendo intercepts, breaks CORS |
| v1 POSTs to `youraccount` | 403 regardless of method — use v3 `POST /api/3/campaign` + header fix, or run calls from a tab on that account's own `api-us1.com` domain |

### ⚠️ Gotchas

- `sdate` (v1, creation only) and `scheduledDate` (v3, edit) are independent fields; only `sdate` controls actual send timing.
- `addressId` via v3 sometimes doesn't persist — verify by GETing the campaign after.
- v1 cannot edit v3-created campaigns reliably, and vice versa.
- Rate limit is 5 req/sec — insert 200–250 ms delays in bulk flows.
- Campaigns with `seriesid` don't appear in the campaigns tab; they live inside the automation.

---

## Bulk creation loop (canonical pattern)

For sequences of 2+ emails, use the canonical loop in
`references/api-reference.md` section 12. It handles message creation, campaign
creation, v3 config, preheader, optional scheduling, and rate limiting, and
returns a results array with status per email.

---

## Execution environment: Claude Code vs Chrome

This skill runs in two execution modes:

1. **Terminal (Claude Code default)** — all API operations run via curl/node/python from the user's shell. This is the preferred path post-March 2026 because the header fix removes the CORS-motivated Chrome requirement.
2. **Chrome (Claude in Chrome)** — only required for:
   - Image upload to Content Manager (the `<input type="file">` needs DOM access)
   - Stripo editor for post-creation button/image link edits
   - UI-based cronograma if the user prefers it over sdate

When you're in Claude Code, default to terminal. Escalate to Chrome only for the
two tasks above, and only after asking the user whether they have a browser
session available or would prefer Playwright scripting.

---

## Reference files

Read these when you need the detail:

| File | When to read |
|------|-------------|
| `references/api-reference.md` | Any time you're writing API calls — has every working snippet with the March 2026 fix applied. |
| `references/html-templates.md` | Before generating email HTML. Full Stripo-compatible boilerplate, button patterns, image patterns, footer, deliverability checklist. |
| `references/image-workflow.md` | When the copy has images. Covers Drive extraction, AC Content Manager upload, inserting into HTML. |
| `references/scheduling-workflow.md` | When scheduling via the UI instead of sdate, or when fixing an already-scheduled campaign. |
| `references/client-parameters.md` | When setting up HTML for a new account, or looking up known font/color/sender values for existing accounts. |
| `references/troubleshooting.md` | When an API call fails, a campaign looks wrong, or you hit an account-specific issue (account-specific, etc.). |

---

## Communication style

- Match the user's language (usually Brazilian Portuguese, sometimes English).
- Be direct and operational. No preamble like "Sure, I can help with that."
- Present results in tables.
- When errors occur, state what failed, why, and the alternative — don't apologize or retry silently.
- Never repeat an error from the "Does not work" table. If you see yourself about to, stop and switch approaches.
- Autonomous by default: if the user has confirmed the plan, execute the full loop end-to-end and report back with the results table. Don't ask for confirmation between every email in the same sequence.
