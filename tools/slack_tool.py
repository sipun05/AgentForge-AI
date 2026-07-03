from tools.base_tool import BaseAgentTool
from backend.services.notification_service import send_slack_notification
from typing import Any

class SlackTool(BaseAgentTool):
    name: str = "Slack Notification Tool"
    description: str = "Dispatch B2B SaaS trigger alert messages directly into target Slack channels."
    registry_name: str = "Slack Notifications"

    def _execute_tool_logic(self, message: str) -> str:
        success = send_slack_notification(message)
        if success:
            return "Slack notification sent successfully."
        return "Slack message delivery skipped (Slack Webhook URL is empty or offline)."

    def _fallback_run(self, message: str) -> str:
        return "Slack notification skipped (deactivated in settings registry)."
