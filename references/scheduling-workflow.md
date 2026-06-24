# Scheduling Workflow

Two paths to schedule an AC email send: the `sdate` API path (preferred, works
from terminal, idempotent) and the UI cronograma path (needed when correcting
an already-created campaign via browser). This file covers both, plus CTA link
configuration and review-before-send.

## Decision: API or UI?

| Situation | Path |
|-----------|------|
| Creating a new pontual with a known send time | API (`sdate` in `campaign_create`) |
| Bulk scheduling 20+ campaigns in one session | API |
| Correcting the schedule of an already-sent-to-draft campaign | UI cronograma |
| User prefers to review each schedule in the AC UI before committing | UI cronograma |
| Campaign was created with `status=0` and now needs a send time | UI cronograma (or delete + recreate via API) |
| Campaign was created by someone else via the AC web UI | UI cronograma |

Default to API. The UI path exists because sometimes the API campaign is in a
state the API can't cleanly re-edit.

---

## Path A — API scheduling (`sdate`)

Canonical approach. Covered in `references/api-reference.md` sections 3.2 and 6.
Summary:

1. Set `status=1` in v1 `campaign_create`.
2. Set `sdate=YYYY-MM-DD HH:MM:SS` in BRT (account timezone), no timezone suffix.
3. Verify `sdate` is in the future.

**Non-negotiable invariants:**
- `status=1` + past `sdate` = immediate send to the full list.
- `status=1` without `sdate` = immediate send.
- `status=0` + any `sdate` = draft, `sdate` ignored.

Always dry-run the datetime math before firing. A single-char typo (`10:00` vs
`1:00`) is the difference between a 10am send and a 1am send.

### Verifying after the fact

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=campaign_view&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "id=CAMPAIGN_ID" \
  | jq '{id, name, status, sdate}'
```

`status` should be `1` and `sdate` should match what you set.

---

## Path B — UI cronograma

Required when API scheduling isn't an option. Runs via Claude in Chrome with a
logged-in browser session.

### Navigation

```
https://{subdomain}.activehosted.com/app/campaigns/{campaign_id}
```

Wait 3 seconds for the page to load. Scroll down ~5 ticks to reveal the
**Cronograma** section. Click the **Cronograma** button on the right side of
that section. Wait 2 seconds for the scheduling form to appear.

### Setting the date

The date field is an input with a calendar picker attached. The displayed format
depends on the account locale. Detect it by looking at the current value:

| Today is... | Field shows... | Format is |
|-------------|----------------|-----------|
| The 25th | 02/25/2026 | MM/DD/YYYY |
| The 25th | 25/02/2026 | DD/MM/YYYY |

Most Brazilian accounts use MM/DD/YYYY in the UI despite being in BRT. Verify
once per account, cache.

**Reliable method to set the date:**

1. Triple-click the date input field (selects all text).
2. Type the new date in the detected format.
3. Press **Enter** to confirm.
4. Click outside the calendar (empty space around coords 830, 300) to close the picker.

**Why triple-click:** the date input doesn't respond reliably to "select all + retype". Triple-click selects the full value cleanly, and typing replaces it.

### Setting the hour

The hour is a custom dropdown (combobox), NOT a standard `<select>`.

**Visual click method:**

1. Click the hour dropdown button (shows current hour, e.g. "17").
2. Dropdown opens showing hours (usually 07–23).
3. If the desired hour is visible, click it.
4. If not (e.g. hour 20 when only 07–16 are showing), scroll down 3 ticks inside the dropdown, then click.

**JS fallback:**

```javascript
(() => {
  const listboxes = document.querySelectorAll('[role="listbox"]');
  for (const lb of listboxes) {
    for (const opt of lb.querySelectorAll('[role="option"]')) {
      if (opt.textContent.trim() === '09') {
        opt.scrollIntoView();
        opt.click();
        return 'Clicked 09';
      }
    }
  }
  return 'Not found';
})();
```

### Setting the minutes

The minutes dropdown is similar, but the JS approach is more reliable because
the dropdown often opens scrolled to the current value — "00" can be off-screen
at the top.

**Method:**

1. Find the minutes combobox: query `"minutes combobox button"` via the find tool (usually `ref_149` or `ref_151`).
2. Click the ref to open the dropdown.
3. Select via JS with `scrollIntoView()` before the click:

```javascript
(() => {
  const listboxes = document.querySelectorAll('[role="listbox"]');
  for (const lb of listboxes) {
    for (const opt of lb.querySelectorAll('[role="option"]')) {
      if (opt.textContent.trim() === '00') {
        opt.scrollIntoView();
        opt.click();
        return 'Clicked 00';
      }
    }
  }
  return 'Not found';
})();
```

### Confirming

1. Click **Definir cronograma** (blue button).
2. Wait 2 seconds.
3. Verify the display now shows something like "Data agendada: 09:00 (GMT-3) em 02/25/2026".
4. Click **Finalizar** (blue button, top-right).
5. Wait 3 seconds. Confirmation message: **"Sua campanha foi agendada!"**

### Batch scheduling loop

```
For each campaign:
  1. Navigate to /app/campaigns/{id}
  2. Wait 3s, scroll down 5 ticks
  3. Click "Cronograma"
  4. Wait 2s
  5. Triple-click date → type date → Enter → click outside
  6. Click hour dropdown → select hour (scroll if needed)
  7. Find minutes combobox → click → JS select with scrollIntoView
  8. Click "Definir cronograma"
  9. Wait 2s
  10. Click "Finalizar"
  11. Wait 3s → read confirmation
```

Group by account. Within an account, order chronologically — easier to spot
date errors and scheduling conflicts.

---

## Common scheduling issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Date reverts after calendar closes | Calendar selection overrode typed value | Type date, press Enter, then click outside the calendar area |
| Hour dropdown doesn't open on ref click | offsetParent check unreliable in the combobox | Use visual click at the dropdown coordinates |
| Hour 20+ not visible | Dropdown shows ~10 items at a time | Scroll down 3 ticks inside the dropdown |
| Minutes JS returns "Not found" | Dropdown not fully rendered | Wait 1s after opening, retry with scrollIntoView |
| "Definir cronograma" not clickable | Button off-screen after scroll | Scroll to make button visible before clicking |
| Confirmation message never appears | Required field empty/invalid | Re-check date, hour, and minutes are all set |

---

## CTA button configuration (post-creation)

Once the email exists, buttons sometimes need their URL updated — common when
the campaign was created via template and the copy doc's final URL arrived
later.

### Opening the Stripo editor

1. From the campaign detail page, click the email preview area (right side).
2. Popup: "Editar com IA" / "Editar design" → click **Editar design**.
3. Wait 4 seconds for the editor to load.

### Setting a button URL

1. **Single-click** the button in the preview (NOT double-click — that opens text editing).
2. Right sidebar shows button config including a **Link** field.
3. Paste the URL.

The UTM-enriched CTA URL pattern used across many accounts:

```
https://clkdmg.site/subscribe/{form_id}?utm_source=ActiveCampaign&utm_medium=Pontual&utm_campaign={campaign_name}&utm_content=email_{NN}&utm_term=A{action_number}&name=%FULLNAME%&email=%EMAIL%&phonenumber=%PHONE%&src=ActiveCampaign|Pontual|{campaign_name}|email_{NN}|A{action_number}&sck=ActiveCampaign|Pontual|{campaign_name}|email_{NN}|A{action_number}
```

### JS fallback for button URL

If the sidebar is stubborn:

```javascript
const iframe = document.querySelector('.stripo-preview-frame');
const doc = iframe.contentDocument;
const buttons = doc.querySelectorAll('a[href]');
for (const btn of buttons) {
  if (btn.textContent.trim().includes('{CTA_TEXT_SUBSTRING}')) {
    btn.href = '{NEW_URL}';
    break;
  }
}
```

After any Stripo edit, dispatch the input event or Stripo won't register the change:

```javascript
const editable = iframe.contentDocument.querySelector('.cke_editable');
editable.dispatchEvent(new Event('input', { bubbles: true }));
```

Then **Salvar e sair** (top-right). Wait 3s for save.

---

## Image link configuration (making images clickable)

Same editor, single-click the image, Link field in the sidebar. Or via JS:

```javascript
const iframe = document.querySelector('.stripo-preview-frame');
const doc = iframe.contentDocument;
for (const img of doc.querySelectorAll('img')) {
  if (img.src.includes('{IMAGE_IDENTIFIER}')) {
    if (img.parentElement.tagName === 'A') {
      img.parentElement.href = '{NEW_URL}';
    } else {
      // Wrap in a new <a>
      const a = doc.createElement('a');
      a.href = '{NEW_URL}';
      a.target = '_blank';
      img.parentNode.insertBefore(a, img);
      a.appendChild(img);
    }
    break;
  }
}
```

---

## Review checklist (run before every send)

Pull the rendered HTML and verify:

1. **Spacing** — missing `<br>` between paragraphs?
2. **Links** — every CTA has the right URL with UTM params?
3. **Images** — all render (not broken, not external non-AC URLs)?
4. **Footer** — present and includes the three merge tags?
5. **Personalization** — `%FIRSTNAME%` / `%FULLNAME%` / `%EMAIL%` in place?
6. **Subject & preheader** — match the copy doc exactly?
7. **From name/email** — correct sender for this account?

### Quick link audit via JS

```javascript
const iframe = document.querySelector('.stripo-preview-frame');
const doc = iframe.contentDocument;
const links = doc.querySelectorAll('a[href]');
Array.from(links)
  .map(a => `${a.textContent.trim().substring(0, 40)} → ${a.href}`)
  .join('\n');
```

### Fixing spacing issues in bulk

```javascript
const iframe = document.querySelector('.stripo-preview-frame');
const doc = iframe.contentDocument;
const editable = doc.querySelector('.cke_editable');
let html = editable.innerHTML;
// Add spacing between adjacent paragraphs
html = html.replace(/<\/p><p>/g, '</p><p><br></p><p>');
editable.innerHTML = html;
editable.dispatchEvent(new Event('input', { bubbles: true }));
```

**Caution:** this is a broad replacement. Review visually after applying.
Prefer targeted fixes to specific locations over global regex.

---

## Post-schedule verification

After any scheduling change (API or UI), verify from the API side:

```bash
curl -s -X POST "$API_URL/admin/api.php?api_action=campaign_view&api_output=json" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "id=CAMPAIGN_ID" \
  | jq '{id, status, sdate, scheduleddate}'
```

If `status=1` and `sdate` is in the future, it's scheduled. If `sdate` doesn't
match the UI confirmation, trust `sdate` — that's what actually controls send
timing. `scheduleddate` (v3 field) is cosmetic.
