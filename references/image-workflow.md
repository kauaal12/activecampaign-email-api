# Image Workflow: Google Drive → ActiveCampaign → Email HTML

Transfers images from Google Drive (or other sources) to AC's Content Manager,
then inserts them into email HTML at the right positions. This path is required
because AC-hosted images don't get blocked or proxied by email clients, while
Drive/Dropbox/CDN images often do.

## Workflow overview

```
Google Drive link → direct image URL → fetch as blob → AC Content Manager → hosted URL → <img> in email HTML
```

## Prerequisites

- Chrome session logged into ActiveCampaign (activehosted.com domain authenticated)
- For API-side insertion: terminal with curl/node/python and `API_URL` / `API_KEY` exported
- Drive files shared at least as "anyone with the link can view" — the fetch will fail otherwise

## When to run this flow

**ALWAYS check for images BEFORE programming any email.** Scan the copy document
for Drive links, image embeds, or phrases like "depoimento da Maria" that imply
an attached screenshot. List every image found and report them to the user.
THEN upload them. THEN write the message with the hosted URLs in place.

Creating a message with placeholder image URLs and patching them in later causes
Stripo to re-encode the HTML on the next edit, which can break inline styles
and strip `class="adapt-img"`.

---

## Step 1 — Extract Google Drive file IDs

Images in copy docs typically appear as one of these link formats:

```
https://drive.google.com/file/d/{FILE_ID}/view
https://drive.google.com/open?id={FILE_ID}
[![][imageN]](https://drive.google.com/file/d/{FILE_ID}/view)   (Google Docs markdown export)
```

Extract the `FILE_ID`. The direct image URL, which renders the bytes without
Drive's UI chrome, is:

```
https://lh3.googleusercontent.com/d/{FILE_ID}
```

If that URL returns a CORS error or an empty blob, the fallback is:

```
https://drive.google.com/uc?export=view&id={FILE_ID}
```

**Extraction script (bash):**

```bash
# Given a copy doc as text, extract all Drive file IDs
grep -oE 'drive\.google\.com/(file/d/|open\?id=)[a-zA-Z0-9_-]+' copy.md \
  | sed -E 's|.*(file/d/|open\?id=)([a-zA-Z0-9_-]+).*|\2|' \
  | sort -u
```

---

## Step 2 — Navigate to AC Content Manager

Open the Content Manager in Chrome:

```
https://{subdomain}.activehosted.com/app/content-manager
```

If the sidebar shows "Conteúdo", click it to reach the file manager. Wait for
the grid of existing images and the "Adicionar um arquivo" button to be visible
before running any upload script.

The Content Manager page is served from `activehosted.com`, NOT from the API
domain. This is the one flow in this skill where `activehosted.com` is the
correct domain — because we're using DOM access (the hidden file input), not
API fetches.

---

## Step 3 — Upload each image via JavaScript

Instead of using the browser file picker (which requires native OS interaction
Claude can't trigger reliably), fetch the image from Drive into a blob, wrap it
as a `File`, and inject it into the hidden `<input type="file" id="file">` on
the Content Manager page.

Run this JS on the Content Manager tab for each image:

```javascript
(async () => {
  try {
    const imageUrl = 'https://lh3.googleusercontent.com/d/{FILE_ID}';
    const response = await fetch(imageUrl);
    if (!response.ok) throw new Error('Fetch failed: ' + response.status);
    const blob = await response.blob();
    if (blob.size === 0) throw new Error('Empty blob — file may not be shared');

    const file = new File([blob], '{DESCRIPTIVE_NAME}.png', { type: 'image/png' });

    const fileInput = document.querySelector('input[type="file"]#file');
    if (!fileInput) throw new Error('File input not found — page may not be fully loaded');

    const dataTransfer = new DataTransfer();
    dataTransfer.items.add(file);
    fileInput.files = dataTransfer.files;
    fileInput.dispatchEvent(new Event('change', { bubbles: true }));

    return JSON.stringify({ success: true, fileName: file.name, fileSize: blob.size });
  } catch (e) {
    return JSON.stringify({ error: e.message });
  }
})()
```

**Rules:**
- Wait 3–4 seconds between uploads for AC to finish processing each one.
- Use descriptive filenames: `eduardo-resultado-10k.png`, `depoimento-maria.png` — helps you find them later in the Content Manager grid.
- `image/png` for screenshots and graphics, `image/jpeg` for photos.
- Take a screenshot after each upload to confirm the new thumbnail appears in the grid.

---

## Step 4 — Extract hosted URLs

After each upload:

1. Click the new image thumbnail to open its detail view.
2. Click the link icon (chain icon, top toolbar near Download/Delete).
3. A modal appears with "Obter URL". Read the URL from the input field:

```javascript
const inputs = document.querySelectorAll('input');
const urls = Array.from(inputs)
  .map(i => i.value)
  .filter(v => v && v.startsWith('http'));
JSON.stringify(urls);
```

Hosted URLs have this shape:

```
https://{subdomain}.activehosted.com/content/{hash}/{date}/{uuid}.png
```

Collect all URLs into a list in order (same order as the copy doc). You'll need
them when building the email HTML.

---

## Step 5 — Insert images into email HTML

Two scenarios: inserting into an email you're about to create, or patching into
an existing email.

### 5a. During fresh email creation

When building the HTML from scratch, insert image blocks at the positions
indicated in the copy doc (usually right after the paragraph that references
them). Use the image pattern from `references/html-templates.md` section 5.

### 5b. Patching into an existing email

Fetch the current HTML, find insertion markers (text near where the image
should go), build the image block, and splice it in:

```bash
# 1. Get current HTML
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/messages/MESSAGE_ID" | jq -r '.message.html' > /tmp/email.html

# 2. Manually or with sed/awk, find the marker and splice.
# 3. PUT the new HTML back.
curl -s -X PUT "$API_URL/api/3/messages/MESSAGE_ID" \
  -H "Api-Token: $API_KEY" \
  -H "Content-Type: application/json" \
  -d "$(jq -n --rawfile html /tmp/email_new.html '{message:{html:$html}}')"
```

**When splicing multiple images:** insert from bottom to top (highest character
position first). This preserves the string offsets of earlier insertion points,
so you don't have to recompute after each splice.

### Image block template for insertion

```html
</td></tr>
<tr><td align="center" style="padding:0;Margin:0;padding-top:10px;padding-bottom:10px">
  <img src="{HOSTED_URL}"
       alt="{DESCRIPTIVE_ALT}"
       width="{WIDTH}"
       style="display:block;border:0;outline:none;text-decoration:none;-ms-interpolation-mode:bicubic;max-width:100%;height:auto;"
       class="adapt-img">
</td></tr>
<tr><td align="left" style="padding:0;Margin:0">
```

Open and close the `<tr>`/`<td>` wrapper so the image becomes a sibling row in
the content table. Don't nest inside an existing `<p>` — that breaks Gmail's
layout.

---

## Bulk upload pattern

For sequences with many images (e.g. six testimonials across three emails):

```javascript
const images = [
  { fileId: 'DRIVE_ID_1', name: 'depoimento-eduardo.png' },
  { fileId: 'DRIVE_ID_2', name: 'depoimento-maria.png' },
  { fileId: 'DRIVE_ID_3', name: 'resultado-joao.png' },
  // ...
];

(async () => {
  const results = [];
  for (const img of images) {
    try {
      const blob = await (await fetch('https://lh3.googleusercontent.com/d/' + img.fileId)).blob();
      const file = new File([blob], img.name, { type: 'image/png' });
      const input = document.querySelector('input[type="file"]#file');
      const dt = new DataTransfer();
      dt.items.add(file);
      input.files = dt.files;
      input.dispatchEvent(new Event('change', { bubbles: true }));
      results.push({ name: img.name, size: blob.size, status: 'uploaded' });
    } catch (e) {
      results.push({ name: img.name, status: 'error', error: e.message });
    }
    await new Promise(r => setTimeout(r, 4000));
  }
  return JSON.stringify(results, null, 2);
})()
```

Then collect URLs by navigating the grid manually (or write a second script to
scrape `<img>` src values from the grid).

---

## Alternate image sources

Not everything comes from Drive. Handle each source:

### Embedded in a Google Doc

Three options, in order of reliability:

1. **Export the doc as HTML** via the Drive API, then pull `<img>` src URLs from the export. These are `googleusercontent.com` URLs that can be fetched the same way as Drive direct URLs.
2. **Download as .docx** and extract images from the `word/media/` folder inside the archive.
3. **Manual save** — ask the user to right-click each image in the doc, save to Drive, and share the Drive links.

### Direct user upload

User attaches an image file to the chat. Save it to `/tmp/` and skip the Drive
step entirely:

```javascript
// In Chrome: fetch the file from a local path isn't possible, but you can
// use a data URL or file input instead. Easiest path: have the user drag
// the image into the Content Manager themselves, then extract the URL.
```

In Claude Code terminal mode, upload via the API if the account supports it
(check `GET /api/3/media` — 404 means the endpoint isn't enabled on this plan).

### HubSpot CDN or other external host

For a HubSpot-migrated account emails, images are on the HubSpot CDN
(`14488732.fs1.hubspotusercontent-na1.net`) and work directly as external URLs
because the template specifically accepts them. This is an exception, not the
rule. For every other client, upload to AC.

---

## Troubleshooting

| Problem | Cause | Solution |
|---------|-------|----------|
| `fetch()` returns CORS error | lh3 URL blocked by referrer check | Use `https://drive.google.com/uc?export=view&id={FILE_ID}` |
| Empty blob / 0 bytes | File not shared publicly | Ask user to change Drive sharing to "anyone with the link" |
| Upload doesn't appear in grid | Change event didn't fire | Refresh Content Manager and retry; check `fileInput` exists |
| "Ocorreu um erro" on Content Manager | AC UI bug | Click "Conteúdo" in sidebar to reload the manager |
| Image too large (>5 MB) | Hi-res photo | Compress with `sharp`/`imagemagick` before upload, or use JPEG |
| v3 PUT returns 400 after splicing | HTML malformed (unclosed tag) | Validate with `tidy -xml` before PUT |
| Image appears in email preview but not live test | External URL (not AC-hosted) | Verify URL starts with `{subdomain}.activehosted.com` or `img-us3.com` |

---

## Image best practices for email

- **Alt text**: always descriptive. Screen readers and image-blocked clients depend on it. Gmail Promotions tab also uses alt text for sorting.
- **Consistent widths**: all images in the same email should match.
- **File size**: under 200 KB per image. Compress with TinyPNG or equivalent if over.
- **Format**: PNG for screenshots and graphics with transparency, JPEG for photos.
- **Text-to-image ratio**: keep at 60/40 or better. Image-heavy emails are flagged by spam filters.
- **Total HTML including image tags**: under 100 KB (Gmail clips at 102 KB).
- **Don't rely on images alone** to convey critical information — 25%+ of recipients block images by default, especially on mobile.
