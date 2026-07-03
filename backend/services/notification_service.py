import requests
from backend.config import settings

def send_slack_notification(message: str) -> bool:
    """Dispatches a notification string payload to the configured Slack webhook URL."""
    if not settings.SLACK_WEBHOOK_URL:
        print("[INFO] Slack Webhook URL not configured. Skipping alert dispatch.")
        return False
        
    try:
        # Standard Slack payload structure
        payload = {
            "text": f"🚀 *ProspectIQ Discovery Alert* \n{message}"
        }
        
        response = requests.post(
            settings.SLACK_WEBHOOK_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        
        if response.status_code == 200:
            print("[OK] Slack alert triggered successfully.")
            return True
        else:
            print(f"[WARNING] Slack webhook returned error status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"[ERROR] Slack notification dispatch failed: {str(e)}")
        return False
