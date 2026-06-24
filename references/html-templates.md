# HTML Email Templates

Stripo-compatible XHTML 1.0 Transitional boilerplate and component patterns.
Every email created by this skill uses this structure. It renders consistently
across Gmail, Outlook (desktop + OWA), Apple Mail, Yahoo, ProtonMail, and major
mobile clients.

## Table of contents

1. [Full boilerplate template](#1-full-boilerplate-template)
2. [Paragraph pattern](#2-paragraph-pattern)
3. [CTA button pattern (es-button)](#3-cta-button-pattern-es-button)
4. [CTA text link pattern](#4-cta-text-link-pattern)
5. [Image pattern](#5-image-pattern)
6. [Footer pattern](#6-footer-pattern)
7. [Client-specific parameters](#7-client-specific-parameters)
8. [Responsive rules](#8-responsive-rules)
9. [Deliverability checklist](#9-deliverability-checklist)
10. [Composition rules (content level)](#10-composition-rules-content-level)

---

## 1. Full boilerplate template

The complete HTML frame. Replace `{PARAM_*}` with client values (section 7) and
`{CONTENT_BLOCKS}` / `{BUTTON_BLOCK}` / `{FOOTER_BLOCK}` with the pieces from
sections 2–6. Full file also available at `assets/boilerplate.html`.

```html
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:o="urn:schemas-microsoft-com:office:office" lang="und">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8">
<meta name="viewport" content="width=device-width, minimal-ui, initial-scale=1.0, maximum-scale=1.0, user-scalable=0;">
<meta http-equiv="X-UA-Compatible" content="IE=edge">
<meta name="format-detection" content="telephone=no, date=no, email=no, address=no">
<meta name="x-apple-disable-message-reformatting">
<title></title>
<!--[if (mso 16)]><style type="text/css"> a { text-decoration: none; } </style><![endif]-->
<!--[if gte mso 9]><style> sup { font-size: 100% !important; } </style><![endif]-->
<!--[if gte mso 9]><noscript>
  <xml>
    <o:OfficeDocumentSettings>
      <o:AllowPNG></o:AllowPNG>
      <o:PixelsPerInch>96</o:PixelsPerInch>
    </o:OfficeDocumentSettings>
  </xml>
</noscript><![endif]-->
<style type="text/css">
#outlook a { padding:0; }
.es-button { mso-style-priority:100!important; text-decoration:none!important; }
a[x-apple-data-detectors] { color:inherit!important; text-decoration:none!important; font-size:inherit!important; font-family:inherit!important; font-weight:inherit!important; line-height:inherit!important; }
.es-desk-hidden { display:none; float:left; overflow:hidden; width:0; max-height:0; line-height:0; mso-hide:all; }
@media only screen and (max-width:600px) {
  p, ul li, ol li, a { line-height:150%!important }
  h1, h2, h3, h1 a, h2 a, h3 a { line-height:120% }
  h1 { font-size:30px!important; text-align:center }
  h2 { font-size:26px!important; text-align:center }
  h3 { font-size:20px!important; text-align:center }
  .es-header-body h1 a, .es-content-body h1 a, .es-footer-body h1 a { font-size:30px!important; text-align:left }
  .es-header-body h2 a, .es-content-body h2 a, .es-footer-body h2 a { font-size:26px!important; text-align:left }
  .es-header-body h3 a, .es-content-body h3 a, .es-footer-body h3 a { font-size:20px!important; text-align:left }
  .es-menu td a { font-size:13px!important }
  .es-header-body p, .es-header-body ul li, .es-header-body ol li, .es-header-body a { font-size:16px!important }
  .es-content-body p, .es-content-body ul li, .es-content-body ol li, .es-content-body a { font-size:16px!important }
  .es-footer-body p, .es-footer-body ul li, .es-footer-body ol li, .es-footer-body a { font-size:16px!important }
  .es-infoblock p, .es-infoblock ul li, .es-infoblock ol li, .es-infoblock a { font-size:12px!important }
  *[class="gmail-fix"] { display:none!important }
  .es-m-txt-c, .es-m-txt-c h1, .es-m-txt-c h2, .es-m-txt-c h3 { text-align:center!important }
  .es-m-txt-r, .es-m-txt-r h1, .es-m-txt-r h2, .es-m-txt-r h3 { text-align:right!important }
  .es-m-txt-l, .es-m-txt-l h1, .es-m-txt-l h2, .es-m-txt-l h3 { text-align:left!important }
  .es-m-txt-r img, .es-m-txt-c img, .es-m-txt-l img { display:inline!important }
  .es-button-border { display:inline-block!important }
  a.es-button, button.es-button { font-size:20px!important; display:inline-block!important }
  .es-adaptive table, .es-left, .es-right { width:100%!important }
  .ac-footer, .es-content table, .es-header table, .es-footer table, .es-content, .es-footer, .es-header { width:100%!important; max-width:600px!important }
  .ac-footer td, .ac-footer p, .es-adapt-td { display:block!important; width:100%!important }
  .adapt-img { width:100%!important; height:auto!important }
  .es-m-p0 { padding:0px!important }
  .es-m-p0r { padding-right:0px!important }
  .es-m-p0l { padding-left:0px!important }
  .es-m-p0t { padding-top:0px!important }
  .es-m-p0b { padding-bottom:0!important }
  .es-m-p20b { padding-bottom:20px!important }
  .es-mobile-hidden, .es-hidden { display:none!important }
  tr.es-desk-hidden, td.es-desk-hidden, table.es-desk-hidden { width:auto!important; overflow:visible!important; float:none!important; max-height:inherit!important; line-height:inherit!important }
  tr.es-desk-hidden { display:table-row!important }
  table.es-desk-hidden { display:table!important }
  td.es-desk-menu-hidden { display:table-cell!important }
  .es-menu td { width:1%!important }
  table.es-table-not-adapt, .esd-block-html table { width:auto!important }
  table.es-social { display:inline-block!important }
  table.es-social td { display:inline-block!important }
  .es-desk-hidden { display:table-row!important; width:auto!important; overflow:visible!important; max-height:inherit!important }
}
@media screen and (max-width:384px) {
  .mail-message-content { width:414px!important }
}
</style>
</head>
<body class="es-wrapper-color" lang="und" style="font-family:{PARAM_FONT_FAMILY};width:100%;-webkit-text-size-adjust:100%;-ms-text-size-adjust:100%;padding:0;Margin:0;background-color:#FFFFFF">
<table class="es-wrapper" width="100%" cellspacing="0" cellpadding="0" role="none" style="mso-table-lspace:0pt;mso-table-rspace:0pt;border-collapse:collapse;border-spacing:0px;padding:0;Margin:0;width:100%;background-repeat:repeat;background-position:center top;height:100%;background-color:#FFFFFF">
<tr><td valign="top" style="padding:0;Margin:0">
<table class="es-content" cellspacing="0" cellpadding="0" align="center" role="none" style="mso-table-lspace:0pt;mso-table-rspace:0pt;border-collapse:collapse;border-spacing:0px;table-layout:fixed !important;width:100%">
<tr><td align="center" style="padding:0;Margin:0">
<table class="es-content-body" cellspacing="0" cellpadding="0" align="center" role="none" style="mso-table-lspace:0pt;mso-table-rspace:0pt;border-collapse:collapse;border-spacing:0px;background-color:#FFFFFF;width:650px">
<tr><td align="left" style="padding:0;Margin:0;padding-top:20px;padding-left:20px;padding-right:20px">
<table cellpadding="0" cellspacing="0" width="100%" role="none" style="mso-table-lspace:0pt;mso-table-rspace:0pt;border-collapse:collapse;border-spacing:0px">
<tr><td align="center" valign="top" style="padding:0;Margin:0;width:610px">
<table cellpadding="0" cellspacing="0" width="100%" role="presentation" style="mso-table-lspace:0pt;mso-table-rspace:0pt;border-collapse:collapse;border-spacing:0px">
<tr><td align="left" style="padding:0;Margin:0">

{CONTENT_BLOCKS}

</td></tr>

{BUTTON_BLOCK}

<tr><td align="left" style="padding:0;Margin:0">

{AFTER_BUTTON_CONTENT}

</td></tr>
</table></td></tr></table></td></tr></table></td></tr></table></td></tr></table>

{FOOTER_BLOCK}

</body>
</html>
```

---

## 2. Paragraph pattern

Every paragraph uses this exact inline style. Paragraphs are separated by a
`<br>` between `</p>` and the next `<p>`, NOT by stacking two `<p>` tags or by
`<p>&nbsp;</p>`.

```html
<p style="Margin:0;-webkit-text-size-adjust:none;-ms-text-size-adjust:none;mso-line-height-rule:exactly;font-family:{PARAM_FONT_FAMILY};line-height:{PARAM_LINE_HEIGHT};color:#000000;font-size:{PARAM_FONT_SIZE}">Text here.</p>
<br>
<p style="Margin:0;-webkit-text-size-adjust:none;-ms-text-size-adjust:none;mso-line-height-rule:exactly;font-family:{PARAM_FONT_FAMILY};line-height:{PARAM_LINE_HEIGHT};color:#000000;font-size:{PARAM_FONT_SIZE}">Next paragraph.</p>
```

**Bold text:**
```html
<b>bold</b>
```

**Inline link in a paragraph:**
```html
<a target="_blank" href="{URL}" style="-webkit-text-size-adjust:none;-ms-text-size-adjust:none;mso-line-height-rule:exactly;text-decoration:underline;color:{PARAM_LINK_COLOR};font-size:{PARAM_FONT_SIZE}">link text</a>
```

**Personalization tags** (ActiveCampaign substitutes these on send):
- `%FIRSTNAME%`, `%LASTNAME%`, `%FULLNAME%`
- `%EMAIL%`
- `%PHONE%`
- `%{CUSTOM_FIELD_PERSTAG}%` — for custom fields by perstag name

---

## 3. CTA button pattern (es-button)

The button uses MSO conditional rendering for Outlook plus standard HTML for
other clients. Insert as a pair of `<tr>` rows inside the content table (that's
why the boilerplate has `{BUTTON_BLOCK}` as its own slot).

```html
<tr><td align="center" height="24" style="padding:0;Margin:0"></td></tr>
<tr><td align="center" style="padding:0;Margin:0">
<!--[if mso]><a href="{CTA_URL}" target="_blank" hidden>
  <v:roundrect xmlns:v="urn:schemas-microsoft-com:vml" xmlns:w="urn:schemas-microsoft-com:office:word" esdevVmlButton href="{CTA_URL}"
    style="height:49px; v-text-anchor:middle; width:280px" arcsize="6%" stroke="f" fillcolor="{PARAM_BUTTON_COLOR}">
    <w:anchorlock></w:anchorlock>
    <center style='color:#ffffff; font-family:{PARAM_FONT_FAMILY}; font-size:16px; font-weight:700; line-height:16px; mso-text-raise:1px'>{CTA_TEXT}</center>
  </v:roundrect></a>
<![endif]-->
<!--[if !mso]><!-- --><span class="msohide es-button-border" style="border-style:solid;border-color:{PARAM_BUTTON_COLOR};background:{PARAM_BUTTON_COLOR};border-width:0px;display:inline-block;border-radius:3px;width:auto;mso-hide:all"><a href="{CTA_URL}" class="es-button es-button-1" target="_blank" style="mso-style-priority:100 !important;text-decoration:none;-webkit-text-size-adjust:none;-ms-text-size-adjust:none;mso-line-height-rule:exactly;color:#FFFFFF;font-size:16px;display:inline-block;background:{PARAM_BUTTON_COLOR};border-radius:3px;font-family:{PARAM_FONT_FAMILY};font-weight:bold;font-style:normal;line-height:19.2px;width:auto;text-align:center;padding:15px 20px;mso-padding-alt:0;mso-border-alt:10px solid {PARAM_BUTTON_COLOR}">{CTA_TEXT}</a>
</span>
<!--<![endif]--></td></tr>
<tr><td align="center" height="24" style="padding:0;Margin:0"></td></tr>
```

---

## 4. CTA text link pattern

Simpler CTA with a `>>` prefix. Often performs better in direct-response copy
because it reads like "next step" rather than "advertisement". Goes inline as a
paragraph, not as a separate `<tr>`.

```html
<p style="Margin:0;-webkit-text-size-adjust:none;-ms-text-size-adjust:none;mso-line-height-rule:exactly;font-family:{PARAM_FONT_FAMILY};line-height:{PARAM_LINE_HEIGHT};color:#000000;font-size:{PARAM_FONT_SIZE}"><b><u><a target="_blank" href="{CTA_URL}" style="-webkit-text-size-adjust:none;-ms-text-size-adjust:none;mso-line-height-rule:exactly;text-decoration:underline;color:{PARAM_LINK_COLOR};font-size:{PARAM_FONT_SIZE}">&gt;&gt; {CTA_TEXT}</a></u></b></p>
```

**Which to use:**
- **Button** — launches, webinars, sales pages, anything where you want a visual anchor.
- **Text link** — nurture emails, follow-ups, plain text emails where a button would feel pushy. Two text links at different points in the body often outperforms one button.

---

## 5. Image pattern

Images MUST be hosted on AC servers. External URLs (Drive, Dropbox, CDNs) get
proxied or blocked by Gmail's image-caching layer. See `references/image-workflow.md`
for the upload process.

```html
<tr><td align="center" style="padding:0;Margin:0;padding-top:10px;padding-bottom:10px">
<img src="{IMAGE_URL}" alt="{ALT_TEXT}" width="{WIDTH}" style="display:block;border:0;outline:none;text-decoration:none;-ms-interpolation-mode:bicubic;max-width:100%;height:auto;" class="adapt-img">
</td></tr>
```

**Width reference:**

| Image role | Width |
|------------|-------|
| Full-width content image | 610 |
| Phone screenshot or testimonial | 300–350 (centered, looks proportional) |
| Logo or icon | 150–200 |
| Signature photo | 80–120 |

All images in the same email should share a width for visual consistency. Always
include descriptive `alt` text — screen readers and image-blocked clients rely
on it, and it also helps Gmail's Promotions tab sorting.

### Multiple images

Keep padding consistent between adjacent images:

```html
<tr><td align="center" style="padding:0;Margin:0;padding-top:15px;padding-bottom:5px">
<img src="{URL_1}" alt="{ALT_1}" width="610" style="display:block;border:0;outline:none;text-decoration:none;max-width:100%;height:auto;" class="adapt-img">
</td></tr>

<tr><td align="center" style="padding:0;Margin:0;padding-top:5px;padding-bottom:15px">
<img src="{URL_2}" alt="{ALT_2}" width="610" style="display:block;border:0;outline:none;text-decoration:none;max-width:100%;height:auto;" class="adapt-img">
</td></tr>
```

---

## 6. Footer pattern

Always include this block at the bottom of the email (outside the main content
table). It handles unsubscribe compliance, sender identification, and LGPD/
CAN-SPAM requirements.

```html
<table class="ac-footer" cellspacing="0" cellpadding="0" align="center" role="none" style="mso-table-lspace:0pt;mso-table-rspace:0pt;border-collapse:collapse;border-spacing:0px;table-layout:fixed !important;width:100%;background-color:transparent;background-repeat:repeat;background-position:center top">
<tr><td align="center" style="padding:0;Margin:0;padding-top:20px;padding-bottom:20px;background:inherit;font-family:inherit;font-size:12px;color:inherit">
<p style="Margin:0;-webkit-text-size-adjust:none;-ms-text-size-adjust:none;mso-line-height-rule:exactly;font-family:inherit;line-height:150%;color:inherit;font-size:inherit">Enviado para: %EMAIL%<br><br><a style="-webkit-text-size-adjust:none;-ms-text-size-adjust:none;mso-line-height-rule:exactly;text-decoration:underline;color:inherit;font-size:inherit;font-family:inherit;font-weight:inherit" href="%UNSUBSCRIBELINK%" target="_blank">Cancelar inscrição</a><br><br><span class="perstag_address" style="color:inherit;font-family:inherit;font-size:inherit">%SENDER-INFO-SINGLELINE%</span></p>
</td></tr></table>
```

The three merge tags (`%EMAIL%`, `%UNSUBSCRIBELINK%`, `%SENDER-INFO-SINGLELINE%`)
are filled in by AC on send. Do not replace them with hardcoded values.

---

## 7. Client-specific parameters

These values change per account. Detect on first use (pull an existing message via
`GET /api/3/messages/{id}` and extract from its HTML), then cache for the session.
Known values are also kept in `references/client-parameters.md`.

| Parameter | Default | Common variants |
|-----------|---------|-----------------|
| `{PARAM_FONT_FAMILY}` | `helvetica, 'helvetica neue', arial, verdana, sans-serif` | `merriweather, georgia, 'times new roman', serif` (editorial clients) |
| `{PARAM_FONT_SIZE}` | `16px` | `18px` (editorial clients) |
| `{PARAM_LINE_HEIGHT}` | `24px` | `27px` (editorial clients) |
| `{PARAM_LINK_COLOR}` | `#004CFF` | varies |
| `{PARAM_BUTTON_COLOR}` | `#004CFF` | `#143C01` (editorial clients), brand-specific |
| `{PARAM_CONTENT_WIDTH}` | `650` | almost always 650 |

**Detection snippet:**

```bash
curl -s -H "Api-Token: $API_KEY" "$API_URL/api/3/messages?limit=1" \
  | jq -r '.messages[0].id' \
  | xargs -I{} curl -s -H "Api-Token: $API_KEY" "$API_URL/api/3/messages/{}" \
  | jq -r '.message.html' > /tmp/ref.html

# Then grep for the patterns:
grep -oE 'font-family:[^;"]+' /tmp/ref.html | head -3
grep -oE 'font-size:[0-9]+px' /tmp/ref.html | sort -u
grep -oE 'color:#[0-9A-Fa-f]{6}' /tmp/ref.html | sort -u
```

---

## 8. Responsive rules

The `@media max-width:600px` block in the `<style>` tag handles responsive
behavior:
- All nested tables stack to 100% width
- Font sizes normalize to 16px on mobile
- Images scale to 100% with `.adapt-img`
- Buttons display as inline-block
- Content max-width caps at 600px
- `.es-mobile-hidden` elements disappear

**Do NOT rely on media queries alone.** Some clients (notably older versions of
Outlook, and Gmail's app in certain configs) strip `<style>` blocks. Inline
styles are the primary mechanism; media queries are enhancement.

---

## 9. Deliverability checklist

Verify before every message creation:

- [ ] Total HTML under 100 KB (Gmail clips at 102 KB)
- [ ] Every `<img>` has an `alt` attribute
- [ ] Text-to-image ratio is 60/40 or better (measure by rendered byte count of text vs image count × avg. size)
- [ ] No JavaScript, iframes, forms, audio, or video
- [ ] All styles inline (media queries in `<style>` are the only exception)
- [ ] No CSS shorthand (write `padding-top: 10px` not `padding: 10px 0 0 0` — some clients parse shorthand inconsistently)
- [ ] No `position`, `float`, or `clear` properties
- [ ] All tags lowercase and properly closed
- [ ] `<!DOCTYPE>` present
- [ ] `<meta charset="utf-8">` present
- [ ] No link shorteners (bit.ly, tinyurl — flagged by spam filters)
- [ ] Unsubscribe link present (`%UNSUBSCRIBELINK%`)
- [ ] `%SENDER-INFO-SINGLELINE%` in footer
- [ ] Subject line under 50 characters (ideal 30–40)
- [ ] No ALL CAPS, no excessive punctuation (`!!!`, `???`), no spam trigger words in subject
- [ ] Font is email-safe (no Google Fonts in body)

---

## 10. Composition rules (content level)

These apply to the copy inside the HTML, regardless of the template structure.
They reflect standing editorial rules for this context.

- **Never use em-dash (—).** Replace with comma, colon, period, or parentheses as appropriate. This applies to all composed content.
- **Never use the "não é X, é Y" construction.** It reads as manipulative direct-response cliché. Restate the positive claim directly.
- **Don't stack persuasion triggers.** One scarcity or one social-proof beat per email, not three. Stacking makes the email feel like an ad.
- **CTAs should be conversational, not imperative.** "Veja os detalhes aqui" beats "CLIQUE AGORA". The `>>` text link is especially good for this tone.
- **All clinical, scientific, or numerical claims must be verifiable.** If the copy doc doesn't cite a source, ask. Don't invent statistics. Don't approximate medical data.
- **Placeholders are fine for unknowns.** `{DATA_DO_EVENTO}`, `{NOME_DO_PALESTRANTE}` — flag them in the results table so the user fills before sending.
