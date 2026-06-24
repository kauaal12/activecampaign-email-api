# Client-Specific Parameters

Cache of known per-account values: subdomains, fonts, colors, senders, common
list/address IDs, and account-specific gotchas. Update as new accounts onboard.

## How to use this file

When starting work on an account, look it up here first. If it's not listed,
run the detection snippet from `references/html-templates.md` section 7 against
an existing message, then add the new entry to this file.

---

## Default parameters (unknown accounts)

When the account isn't listed here and no existing message is available:

| Parameter | Default |
|-----------|---------|
| Font family | `helvetica, 'helvetica neue', arial, verdana, sans-serif` |
| Font size | `16px` |
| Line height | `24px` |
| Link color | `#004CFF` |
| Button color | `#004CFF` |
| Content width | `650` |

These match the Stripo default used across most most clients and render
consistently across all major email clients.

---

## Adding a new account

Template to append:

```markdown
### {account-name} ({client})

| Field | Value |
|-------|-------|
| Subdomain | `{subdomain}` |
| API URL | `https://{subdomain}.api-us1.com` |
| Font family | `...` |
| Font size | ... |
| Line height | ... |
| Link color | `#...` |
| Button color | `#...` |
| Content width | ... |

Notes:
- {any account-specific gotchas, sender identities, list configurations}
```

Detect the values by running:

```bash
# Get the most recent sent message
MID=$(curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/messages?limit=1&orders%5Bmdate%5D=desc" | jq -r '.messages[0].id')

# Pull HTML
curl -s -H "Api-Token: $API_KEY" \
  "$API_URL/api/3/messages/$MID" | jq -r '.message.html' > /tmp/ref.html

# Extract key patterns
echo "=== Font families ==="
grep -oE "font-family:[^;\"']+" /tmp/ref.html | sort -u | head -5

echo "=== Font sizes ==="
grep -oE "font-size:[0-9]+px" /tmp/ref.html | sort -u | head -5

echo "=== Line heights ==="
grep -oE "line-height:[0-9]+px" /tmp/ref.html | sort -u | head -5

echo "=== Colors ==="
grep -oE "color:#[0-9A-Fa-f]{6}" /tmp/ref.html | sort -u | head -10

echo "=== Background colors (buttons) ==="
grep -oE "background(-color)?:#[0-9A-Fa-f]{6}" /tmp/ref.html | sort -u | head -5
```
