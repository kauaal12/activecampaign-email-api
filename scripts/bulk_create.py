#!/usr/bin/env python3
"""
Bulk create ActiveCampaign emails (messages + campaigns + config + preheader).

Uses the March 2026 Api-Token header fix for all v1 POSTs. Rate-limited at
250ms between calls within an email and 300ms between emails, which keeps
well under the 5 req/sec ceiling.

Usage:
    export AC_API_URL="https://subdomain.api-us1.com"
    export AC_API_KEY="your_api_key"
    python bulk_create.py config.json

config.json shape:
{
    "from_email": "sender@domain.com",
    "from_name": "Sender Name",
    "list_id": 3,
    "address_id": 2,
    "automation_id": null,           // int if automação, null if pontual
    "segment_id": null,              // int if using a segment, null otherwise
    "emails": [
        {
            "name": "[AUTO][A01][PRODUCT][ONBOARDING][E01]",
            "subject": "Subject line",
            "preheader": "Preheader text",
            "html_path": "/tmp/email_01.html",
            "sdate": null            // "YYYY-MM-DD HH:MM:SS" for pontual, null for automation
        }
    ]
}
"""

import json
import os
import sys
import time
from datetime import datetime

import requests


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_sdate(sdate: str | None, automation_id: int | None) -> None:
    """Fail fast on schedule errors before touching the API."""
    if automation_id is not None:
        if sdate is not None:
            raise ValueError(
                f"sdate set but automation_id also set. Automation emails do not use sdate."
            )
        return

    if sdate is None:
        raise ValueError(
            "Pontual email (no automation_id) must have sdate set. "
            "Set sdate to a future YYYY-MM-DD HH:MM:SS or use status=0 manually."
        )

    try:
        dt = datetime.strptime(sdate, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        raise ValueError(f"sdate '{sdate}' is not YYYY-MM-DD HH:MM:SS format.")

    if dt < datetime.now():
        raise ValueError(
            f"sdate '{sdate}' is in the past. "
            f"Campaign would send immediately. Aborting."
        )


def create_message(
    api_url: str,
    api_key: str,
    subject: str,
    from_email: str,
    from_name: str,
    html: str,
    list_id: int,
) -> str:
    """v1 message_add with header fix. Returns message_id."""
    r = requests.post(
        f"{api_url}/admin/api.php",
        headers={
            "Api-Token": api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        },
        params={"api_action": "message_add", "api_output": "json"},
        data={
            "format": "mime",
            "subject": subject,
            "fromemail": from_email,
            "fromname": from_name,
            "reply2": from_email,
            "priority": "3",
            "charset": "utf-8",
            "encoding": "quoted-printable",
            "htmlconstructor": "editor",
            "html": html,
            f"p[{list_id}]": str(list_id),
        },
        timeout=30,
    )
    r.raise_for_status()
    data = r.json()
    if data.get("result_code") != 1:
        raise RuntimeError(f"message_add failed: {data.get('result_message')}")
    return str(data["id"])


def create_campaign(
    api_url: str,
    api_key: str,
    name: str,
    message_id: str,
    list_id: int,
    automation_id: int | None,
    sdate: str | None,
) -> str:
    """v1 campaign_create with header fix. Returns campaign_id."""
    data = {
        "type": "single",
        "name": name,
        "status": "1" if sdate else "0",
        "public": "1",
        "tracklinks": "all",
        "trackreads": "1",
        f"p[{list_id}]": str(list_id),
        f"m[{message_id}]": "100",
    }
    if automation_id:
        data["seriesid"] = str(automation_id)
    if sdate:
        data["sdate"] = sdate

    r = requests.post(
        f"{api_url}/admin/api.php",
        headers={
            "Api-Token": api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        },
        params={"api_action": "campaign_create", "api_output": "json"},
        data=data,
        timeout=30,
    )
    r.raise_for_status()
    resp = r.json()
    if resp.get("result_code") != 1:
        raise RuntimeError(f"campaign_create failed: {resp.get('result_message')}")
    return str(resp["id"])


def configure_campaign(
    api_url: str,
    api_key: str,
    campaign_id: str,
    list_id: int,
    address_id: int,
    segment_id: int | None = None,
) -> None:
    """v3 PUT /campaigns/{id}/edit. Sets list, tracking, address, optional segment."""
    config = {
        "listIds": [int(list_id)],
        "readTrackingEnabled": True,
        "linkTrackingEnabled": True,
        "replyTrackingEnabled": True,
        "publicCampaignArchive": True,
        "googleAnalyticsLinkTrackingEnabled": False,
        "addressId": int(address_id),
    }
    if segment_id:
        config["segmentId"] = int(segment_id)

    r = requests.put(
        f"{api_url}/api/3/campaigns/{campaign_id}/edit",
        headers={"Api-Token": api_key, "Content-Type": "application/json"},
        json=config,
        timeout=30,
    )
    r.raise_for_status()


def set_preheader(api_url: str, api_key: str, message_id: str, preheader: str) -> None:
    """v3 PUT /messages/{id}. Required because v1 message_add ignores preheader."""
    r = requests.put(
        f"{api_url}/api/3/messages/{message_id}",
        headers={"Api-Token": api_key, "Content-Type": "application/json"},
        json={"message": {"preheader_text": preheader}},
        timeout=30,
    )
    r.raise_for_status()


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 1

    api_url = os.environ.get("AC_API_URL")
    api_key = os.environ.get("AC_API_KEY")
    if not api_url or not api_key:
        print("ERROR: set AC_API_URL and AC_API_KEY environment variables.")
        return 1

    config = load_config(sys.argv[1])

    # Pre-flight: validate every sdate before touching the API
    for email in config["emails"]:
        validate_sdate(email.get("sdate"), config.get("automation_id"))

    print(f"Pre-flight validation passed for {len(config['emails'])} emails.\n")

    results = []
    for i, email in enumerate(config["emails"]):
        name = email["name"]
        try:
            print(f"[{i + 1}/{len(config['emails'])}] {name}")

            html = open(email["html_path"], "r", encoding="utf-8").read()

            print(f"  1/4 message_add ...", end="", flush=True)
            message_id = create_message(
                api_url,
                api_key,
                email["subject"],
                config["from_email"],
                config["from_name"],
                html,
                config["list_id"],
            )
            print(f" ok (id={message_id})")
            time.sleep(0.25)

            print(f"  2/4 campaign_create ...", end="", flush=True)
            campaign_id = create_campaign(
                api_url,
                api_key,
                name,
                message_id,
                config["list_id"],
                config.get("automation_id"),
                email.get("sdate"),
            )
            print(f" ok (id={campaign_id})")
            time.sleep(0.25)

            print(f"  3/4 configure campaign (v3) ...", end="", flush=True)
            configure_campaign(
                api_url,
                api_key,
                campaign_id,
                config["list_id"],
                config["address_id"],
                config.get("segment_id"),
            )
            print(" ok")
            time.sleep(0.25)

            print(f"  4/4 set preheader (v3) ...", end="", flush=True)
            set_preheader(api_url, api_key, message_id, email["preheader"])
            print(" ok")

            results.append(
                {
                    "email": name,
                    "campaign_id": campaign_id,
                    "message_id": message_id,
                    "status": "OK",
                    "sdate": email.get("sdate"),
                }
            )
        except Exception as e:
            print(f" ERROR: {e}")
            results.append({"email": name, "status": "ERROR", "error": str(e)})

        if i < len(config["emails"]) - 1:
            time.sleep(0.3)

    print("\n" + "=" * 80)
    print("RESULTS")
    print("=" * 80)
    print(f"{'#':<3} {'Campaign':<12} {'Message':<12} {'Name':<50} {'Status':<8}")
    print("-" * 80)
    for i, r in enumerate(results, 1):
        print(
            f"{i:<3} "
            f"{r.get('campaign_id', '-'):<12} "
            f"{r.get('message_id', '-'):<12} "
            f"{r['email'][:48]:<50} "
            f"{r['status']:<8}"
        )
        if r["status"] == "ERROR":
            print(f"     error: {r.get('error')}")

    ok = sum(1 for r in results if r["status"] == "OK")
    print(f"\n{ok}/{len(results)} succeeded.")

    return 0 if ok == len(results) else 2


if __name__ == "__main__":
    sys.exit(main())
