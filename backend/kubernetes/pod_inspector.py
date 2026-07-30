from datetime import datetime, timezone

from kubernetes.kubectl_executor import KubectlExecutor

PROBLEMATIC_WAITING_REASONS = {
    "CrashLoopBackOff",
    "ImagePullBackOff",
    "ErrImagePull",
    "ContainerCreating",
    "CreateContainerError",
    "Error",
}

PROBLEMATIC_TERMINATED_REASONS = {"OOMKilled", "Error"}


class PodInspector:
    """Inspect pod health across all namespaces."""

    def __init__(self, executor: KubectlExecutor | None = None) -> None:
        self.executor = executor or KubectlExecutor()

    def inspect(self) -> dict:
        data, result = self.executor.run_json(["get", "pods", "-A"])

        if data is None:
            return {
                "healthy": False,
                "total_pods": 0,
                "problematic_pods": [],
                "summary": "Failed to retrieve pods",
                "error": result.stderr.strip() or "Unable to fetch pod data",
            }

        items = data.get("items", [])
        problematic_pods: list[dict] = []

        for pod in items:
            metadata = pod.get("metadata", {})
            status = pod.get("status", {})
            name = metadata.get("name", "unknown")
            namespace = metadata.get("namespace", "default")
            phase = status.get("phase", "Unknown")

            if phase == "Pending":
                problematic_pods.append(
                    {
                        "name": name,
                        "namespace": namespace,
                        "status": "Pending",
                        "reason": self._get_pending_reason(status),
                    }
                )
                continue

            if phase == "Failed":
                problematic_pods.append(
                    {
                        "name": name,
                        "namespace": namespace,
                        "status": "Failed",
                        "reason": self._get_failed_reason(status),
                    }
                )
                continue

            for container_status in self._iter_container_statuses(status):
                issue = self._inspect_container_status(container_status)
                if issue:
                    problematic_pods.append(
                        {
                            "name": name,
                            "namespace": namespace,
                            "status": issue,
                            "reason": issue,
                            "container": container_status.get("name"),
                        }
                    )

            if self._is_stuck_container_creating(status, metadata):
                already_listed = any(
                    p["name"] == name and p["namespace"] == namespace
                    for p in problematic_pods
                )
                if not already_listed:
                    problematic_pods.append(
                        {
                            "name": name,
                            "namespace": namespace,
                            "status": "ContainerCreating",
                            "reason": "ContainerCreating (stuck)",
                        }
                    )

        unique_pods = self._deduplicate_pods(problematic_pods)
        healthy = len(unique_pods) == 0

        return {
            "healthy": healthy,
            "total_pods": len(items),
            "problematic_pods": unique_pods,
            "summary": (
                f"All {len(items)} pods appear healthy"
                if healthy
                else f"Found {len(unique_pods)} problematic pod(s) out of {len(items)}"
            ),
        }

    def _iter_container_statuses(self, status: dict) -> list[dict]:
        return status.get("containerStatuses", []) + status.get(
            "initContainerStatuses", []
        )

    def _inspect_container_status(self, container_status: dict) -> str | None:
        state = container_status.get("state", {})

        waiting = state.get("waiting", {})
        if waiting:
            reason = waiting.get("reason", "Waiting")
            if reason in PROBLEMATIC_WAITING_REASONS:
                return reason

        terminated = state.get("terminated", {})
        if terminated:
            reason = terminated.get("reason", "")
            if reason in PROBLEMATIC_TERMINATED_REASONS:
                return reason
            if terminated.get("exitCode", 0) != 0:
                return reason or "Error"

        return None

    def _get_pending_reason(self, status: dict) -> str:
        for container_status in self._iter_container_statuses(status):
            waiting = container_status.get("state", {}).get("waiting", {})
            if waiting.get("reason"):
                return waiting["reason"]
        return status.get("reason", "Pending")

    def _get_failed_reason(self, status: dict) -> str:
        for container_status in self._iter_container_statuses(status):
            terminated = container_status.get("state", {}).get("terminated", {})
            if terminated.get("reason"):
                return terminated["reason"]
        return status.get("reason", "Failed")

    def _is_stuck_container_creating(self, status: dict, metadata: dict) -> bool:
        has_creating = False
        for container_status in self._iter_container_statuses(status):
            waiting = container_status.get("state", {}).get("waiting", {})
            if waiting.get("reason") == "ContainerCreating":
                has_creating = True
                break

        if not has_creating:
            return False

        created_at = metadata.get("creationTimestamp")
        if not created_at:
            return False

        try:
            created_time = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
        except ValueError:
            return False

        age_minutes = (datetime.now(timezone.utc) - created_time).total_seconds() / 60
        return age_minutes >= 5

    def _deduplicate_pods(self, pods: list[dict]) -> list[dict]:
        seen: set[tuple[str, str]] = set()
        unique: list[dict] = []
        for pod in pods:
            key = (pod["namespace"], pod["name"])
            if key in seen:
                continue
            seen.add(key)
            unique.append(pod)
        return unique
