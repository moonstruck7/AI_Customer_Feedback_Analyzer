"""Alert notification dispatchers (SMTP + Slack)."""


def send_email_alert(subject: str, body: str, recipients: list[str]) -> None:
    """Send an alert notification via SMTP."""
    raise NotImplementedError("SMTP notification not implemented yet.")


def send_slack_alert(message: str) -> None:
    """Post an alert notification to the configured Slack webhook."""
    raise NotImplementedError("Slack notification not implemented yet.")
