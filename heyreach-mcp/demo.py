"""
HeyReach MCP Demo
=================
HeyReach is a LinkedIn automation tool with an MCP (Model Context Protocol) server.
This demo shows how to call the HeyReach REST API directly to:
  1. List your active campaigns
  2. Add a lead to a campaign

To use: set your HeyReach API key (found in Settings → API Keys)
Docs: https://documenter.getpostman.com/view/23808049/2sA2xb5F75
"""

import os
import requests
import json

API_KEY = os.getenv("HEYREACH_API_KEY", "YOUR_API_KEY_HERE")
BASE_URL = "https://api.heyreach.io/api/public"

HEADERS = {
    "X-API-KEY": API_KEY,
    "Content-Type": "application/json",
}


def check_auth():
    """Verify API key is set before making requests."""
    if API_KEY == "YOUR_API_KEY_HERE":
        print("❌ Set your API key: export HEYREACH_API_KEY=your_key_here")
        print("   Get it from: HeyReach → Settings → API Keys")
        return False
    return True


def list_campaigns(page: int = 1, page_size: int = 10) -> dict:
    """
    List all campaigns in your HeyReach account.
    Returns campaign names, statuses, and IDs.
    """
    url = f"{BASE_URL}/campaign/GetAll"
    payload = {"page": page, "pageSize": page_size}

    response = requests.post(url, headers=HEADERS, json=payload)
    response.raise_for_status()
    return response.json()


def add_lead_to_campaign(campaign_id: str, linkedin_url: str, first_name: str, last_name: str) -> dict:
    """
    Add a single lead (by LinkedIn URL) to an existing campaign.
    The campaign will then automatically handle outreach sequencing.
    """
    url = f"{BASE_URL}/campaign/AddLeadsToCampaign"
    payload = {
        "campaignId": campaign_id,
        "leads": [
            {
                "profileUrl": linkedin_url,
                "firstName": first_name,
                "lastName": last_name,
            }
        ],
    }

    response = requests.post(url, headers=HEADERS, json=payload)
    response.raise_for_status()
    return response.json()


def main():
    print("=== HeyReach API Demo ===\n")

    if not check_auth():
        return

    # Step 1: List your campaigns
    print("📋 Fetching your campaigns...")
    try:
        campaigns_data = list_campaigns()
        campaigns = campaigns_data.get("items", [])

        if not campaigns:
            print("   No campaigns found. Create one at app.heyreach.io")
            return

        print(f"   Found {len(campaigns)} campaign(s):\n")
        for c in campaigns:
            status = c.get("status", "unknown")
            name = c.get("name", "Unnamed")
            cid = c.get("id", "")
            print(f"   [{status.upper()}] {name} (id: {cid})")

    except requests.HTTPError as e:
        print(f"   API error: {e.response.status_code} — {e.response.text}")
        return

    # Step 2: Add a demo lead to the first active campaign
    active = next((c for c in campaigns if c.get("status") == "active"), None)
    if not active:
        print("\n⚠️  No active campaigns found — skipping lead add demo.")
        print("   Activate a campaign in HeyReach to test the add-lead flow.")
        return

    print(f"\n➕ Adding demo lead to campaign: '{active['name']}'")
    try:
        result = add_lead_to_campaign(
            campaign_id=active["id"],
            linkedin_url="https://www.linkedin.com/in/demo-user-placeholder",
            first_name="Demo",
            last_name="User",
        )
        print(f"   Result: {json.dumps(result, indent=2)}")
    except requests.HTTPError as e:
        print(f"   API error: {e.response.status_code} — {e.response.text}")

    print("\n✅ Done. Your AI agent can now orchestrate this via MCP:")
    print('   npx heyreach-mcp-server --api-key=$HEYREACH_API_KEY')
    print("   Then connect it to Claude Desktop or any MCP client.")


if __name__ == "__main__":
    main()
