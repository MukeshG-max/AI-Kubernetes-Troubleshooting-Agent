from kubernetes.kubectl_executor import KubectlExecutor

DNS_KEYWORDS = ("dns", "name resolution", "lookup", "nxdomain", "no such host")


class NetworkInspector:
    """Inspect services, endpoints, and basic networking issues."""

    def __init__(self, executor: KubectlExecutor | None = None) -> None:
        self.executor = executor or KubectlExecutor()

    def inspect(self) -> dict:
        services_data, services_result = self.executor.run_json(["get", "svc", "-A"])
        endpoints_data, endpoints_result = self.executor.run_json(
            ["get", "endpoints", "-A"]
        )

        if services_data is None:
            return {
                "healthy": False,
                "total_services": 0,
                "issues": [],
                "summary": "Failed to retrieve services",
                "error": services_result.stderr.strip() or "Unable to fetch service data",
            }

        services = services_data.get("items", [])
        endpoints_items = (
            endpoints_data.get("items", []) if endpoints_data is not None else []
        )
        endpoints_by_key = self._index_endpoints(endpoints_items)

        issues: list[dict] = []

        for service in services:
            metadata = service.get("metadata", {})
            spec = service.get("spec", {})
            name = metadata.get("name", "unknown")
            namespace = metadata.get("namespace", "default")
            service_type = spec.get("type", "ClusterIP")
            selector = spec.get("selector") or {}

            if service_type == "ExternalName":
                continue

            if not selector:
                issues.append(
                    {
                        "type": "missing_selector",
                        "service": name,
                        "namespace": namespace,
                        "message": f"Service '{name}' has no pod selector configured",
                    }
                )
                continue

            matching_pods, pods_result = self.executor.run_json(
                [
                    "get",
                    "pods",
                    "-n",
                    namespace,
                    "-l",
                    self._selector_to_label(selector),
                ]
            )

            if matching_pods is None:
                issues.append(
                    {
                        "type": "selector_check_failed",
                        "service": name,
                        "namespace": namespace,
                        "message": pods_result.stderr.strip()
                        or "Unable to verify service selector",
                    }
                )
                continue

            matched_pod_count = len(matching_pods.get("items", []))
            if matched_pod_count == 0:
                issues.append(
                    {
                        "type": "selector_mismatch",
                        "service": name,
                        "namespace": namespace,
                        "selector": selector,
                        "message": (
                            f"Service '{name}' selector matches 0 pods "
                            f"({selector})"
                        ),
                    }
                )

            endpoint_key = (namespace, name)
            endpoint = endpoints_by_key.get(endpoint_key)
            if endpoint is None:
                issues.append(
                    {
                        "type": "missing_endpoints",
                        "service": name,
                        "namespace": namespace,
                        "message": f"Service '{name}' has no endpoints resource",
                    }
                )
                continue

            if not self._endpoint_has_addresses(endpoint):
                issues.append(
                    {
                        "type": "missing_endpoints",
                        "service": name,
                        "namespace": namespace,
                        "message": f"Service '{name}' has no ready endpoint addresses",
                    }
                )

        dns_issues = self._detect_dns_related_issues()
        issues.extend(dns_issues)

        healthy = len(issues) == 0

        return {
            "healthy": healthy,
            "total_services": len(services),
            "issues": issues,
            "summary": (
                f"All {len(services)} service(s) appear healthy"
                if healthy
                else f"Found {len(issues)} networking issue(s)"
            ),
            "endpoints_warning": (
                endpoints_result.stderr.strip()
                if endpoints_data is None and endpoints_result.stderr
                else None
            ),
        }

    def _index_endpoints(self, endpoints_items: list[dict]) -> dict[tuple[str, str], dict]:
        indexed: dict[tuple[str, str], dict] = {}
        for endpoint in endpoints_items:
            metadata = endpoint.get("metadata", {})
            key = (metadata.get("namespace", "default"), metadata.get("name", ""))
            indexed[key] = endpoint
        return indexed

    def _endpoint_has_addresses(self, endpoint: dict) -> bool:
        subsets = endpoint.get("subsets", [])
        for subset in subsets:
            if subset.get("addresses"):
                return True
        return False

    def _selector_to_label(self, selector: dict[str, str]) -> str:
        return ",".join(f"{key}={value}" for key, value in selector.items())

    def _detect_dns_related_issues(self) -> list[dict]:
        events_data, _ = self.executor.run_json(
            ["get", "events", "-A", "--sort-by=.lastTimestamp"]
        )
        if events_data is None:
            return []

        findings: list[dict] = []
        for event in events_data.get("items", []):
            message = (event.get("message") or "").lower()
            if not any(keyword in message for keyword in DNS_KEYWORDS):
                continue

            involved = event.get("involvedObject", {})
            findings.append(
                {
                    "type": "dns_related",
                    "service": involved.get("name", "unknown"),
                    "namespace": involved.get("namespace", "default"),
                    "message": event.get("message", "")[:300],
                    "reason": event.get("reason", ""),
                }
            )

        return findings[-10:]
