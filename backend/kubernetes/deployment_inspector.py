from kubernetes.kubectl_executor import KubectlExecutor


class DeploymentInspector:
    """Inspect deployment health and rollout status."""

    def __init__(self, executor: KubectlExecutor | None = None) -> None:
        self.executor = executor or KubectlExecutor()

    def inspect(self) -> dict:
        data, result = self.executor.run_json(["get", "deployments", "-A"])

        if data is None:
            return {
                "healthy": False,
                "total_deployments": 0,
                "unhealthy_deployments": [],
                "summary": "Failed to retrieve deployments",
                "error": result.stderr.strip() or "Unable to fetch deployment data",
            }

        items = data.get("items", [])
        unhealthy_deployments: list[dict] = []

        for deployment in items:
            metadata = deployment.get("metadata", {})
            spec = deployment.get("spec", {})
            status = deployment.get("status", {})

            name = metadata.get("name", "unknown")
            namespace = metadata.get("namespace", "default")
            desired = spec.get("replicas", 1) or 0
            ready = status.get("readyReplicas", 0) or 0
            available = status.get("availableReplicas", 0) or 0
            unavailable = status.get("unavailableReplicas", 0) or 0
            updated = status.get("updatedReplicas", 0) or 0

            issues: list[str] = []
            conditions = status.get("conditions", [])

            if unavailable > 0:
                issues.append(f"{unavailable} unavailable replica(s)")

            if ready < desired:
                issues.append(f"ready replicas {ready}/{desired}")

            if available < desired:
                issues.append(f"available replicas {available}/{desired}")

            if updated < desired:
                issues.append(f"updated replicas {updated}/{desired}")

            for condition in conditions:
                condition_type = condition.get("type", "")
                condition_status = condition.get("status", "")
                condition_reason = condition.get("reason", "")

                if condition_type == "Available" and condition_status != "True":
                    issues.append(
                        condition.get("message")
                        or condition_reason
                        or "Deployment not available"
                    )

                if condition_reason == "ProgressDeadlineExceeded":
                    issues.append("Rollout deadline exceeded")

                if condition_type == "Progressing" and condition_status == "False":
                    issues.append(
                        condition.get("message")
                        or condition_reason
                        or "Deployment rollout failed"
                    )

            if issues:
                unhealthy_deployments.append(
                    {
                        "name": name,
                        "namespace": namespace,
                        "desired_replicas": desired,
                        "ready_replicas": ready,
                        "available_replicas": available,
                        "unavailable_replicas": unavailable,
                        "issues": issues,
                        "conditions": [
                            {
                                "type": c.get("type"),
                                "status": c.get("status"),
                                "reason": c.get("reason"),
                                "message": (c.get("message") or "")[:200],
                            }
                            for c in conditions
                        ],
                    }
                )

        healthy = len(unhealthy_deployments) == 0

        return {
            "healthy": healthy,
            "total_deployments": len(items),
            "unhealthy_deployments": unhealthy_deployments,
            "summary": (
                f"All {len(items)} deployment(s) appear healthy"
                if healthy
                else f"Found {len(unhealthy_deployments)} unhealthy deployment(s)"
            ),
        }
