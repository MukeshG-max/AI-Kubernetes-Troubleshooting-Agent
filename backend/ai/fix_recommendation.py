class FixRecommendationEngine:
    """Validate and enrich fix recommendations from AI diagnosis."""

    def enrich(self, diagnosis: dict, investigation: dict) -> dict:
        fix = (diagnosis.get("fix") or "").strip()
        kubectl_command = (diagnosis.get("kubectl_command") or "").strip()

        if not kubectl_command:
            kubectl_command = self._suggest_kubectl_command(diagnosis, investigation)

        if not fix:
            fix = "Review the identified root cause and apply the recommended kubectl command."

        return {
            **diagnosis,
            "fix": fix,
            "kubectl_command": kubectl_command,
        }

    def _suggest_kubectl_command(self, diagnosis: dict, investigation: dict) -> str:
        root_cause = (diagnosis.get("root_cause") or "").lower()

        problematic_pods = investigation.get("pods", {}).get("problematic_pods", [])
        if problematic_pods:
            pod = problematic_pods[0]
            name = pod.get("name", "")
            namespace = pod.get("namespace", "default")
            if name:
                if "log" in root_cause or "crash" in root_cause:
                    return f"kubectl logs {name} -n {namespace} --tail=100"
                return f"kubectl describe pod {name} -n {namespace}"

        unhealthy_deployments = investigation.get("deployments", {}).get(
            "unhealthy_deployments", []
        )
        if unhealthy_deployments:
            deployment = unhealthy_deployments[0]
            name = deployment.get("name", "")
            namespace = deployment.get("namespace", "default")
            if name:
                return f"kubectl describe deployment {name} -n {namespace}"

        network_issues = investigation.get("network", {}).get("issues", [])
        if network_issues:
            issue = network_issues[0]
            name = issue.get("service", "")
            namespace = issue.get("namespace", "default")
            if name:
                return f"kubectl describe svc {name} -n {namespace}"

        return ""
