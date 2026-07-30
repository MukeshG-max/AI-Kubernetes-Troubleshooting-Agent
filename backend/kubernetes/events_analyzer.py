from kubernetes.kubectl_executor import KubectlExecutor

TARGET_EVENT_REASONS = {
    "FailedScheduling",
    "BackOff",
    "FailedMount",
    "FailedPull",
    "ErrImagePull",
    "Unhealthy",
}


class EventsAnalyzer:
    """Analyze cluster events for common failure patterns."""

    def __init__(self, executor: KubectlExecutor | None = None) -> None:
        self.executor = executor or KubectlExecutor()

    def analyze(self) -> dict:
        data, result = self.executor.run_json(
            ["get", "events", "-A", "--sort-by=.lastTimestamp"]
        )

        if data is None:
            return {
                "healthy": False,
                "total_events": 0,
                "findings": [],
                "summary": "Failed to retrieve events",
                "error": result.stderr.strip() or "Unable to fetch event data",
            }

        items = data.get("items", [])
        findings: list[dict] = []

        for event in items:
            reason = event.get("reason", "")
            event_type = event.get("type", "")
            involved = event.get("involvedObject", {})
            message = event.get("message", "")

            is_relevant = reason in TARGET_EVENT_REASONS or event_type == "Warning"
            if not is_relevant:
                continue

            findings.append(
                {
                    "reason": reason or "Warning",
                    "type": event_type,
                    "namespace": involved.get("namespace", "default"),
                    "resource_kind": involved.get("kind", "Unknown"),
                    "resource_name": involved.get("name", "unknown"),
                    "message": message[:300],
                    "count": event.get("count", 1),
                    "last_timestamp": event.get("lastTimestamp")
                    or event.get("eventTime"),
                }
            )

        recent_findings = findings[-30:]
        healthy = len(recent_findings) == 0

        return {
            "healthy": healthy,
            "total_events": len(items),
            "findings": recent_findings,
            "summary": (
                "No concerning events detected"
                if healthy
                else f"Found {len(recent_findings)} relevant event(s)"
            ),
        }
