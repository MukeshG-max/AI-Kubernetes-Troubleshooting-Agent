import re

from kubernetes.kubectl_executor import KubectlExecutor

LOG_KEYWORDS = re.compile(
    r"(exception|error|failed|failure|connection refused|refused|"
    r"missing|not found|env|environment|image|pull|startup|fatal|oom|crash)",
    re.IGNORECASE,
)

MAX_TAIL_LINES = 100
MAX_HIGHLIGHT_LINES = 25
MAX_EXCERPT_CHARS = 2000


class LogsCollector:
    """Collect concise logs from problematic pods."""

    def __init__(self, executor: KubectlExecutor | None = None) -> None:
        self.executor = executor or KubectlExecutor()

    def collect(self, problematic_pods: list[dict]) -> dict:
        if not problematic_pods:
            return {
                "collected_for": [],
                "logs": [],
                "summary": "No problematic pods found; log collection skipped",
            }

        logs: list[dict] = []
        collected_for: list[str] = []

        for pod in problematic_pods:
            name = pod["name"]
            namespace = pod["namespace"]
            pod_key = f"{namespace}/{name}"
            collected_for.append(pod_key)

            current_logs = self._fetch_logs(name, namespace, previous=False)
            if current_logs:
                logs.append(current_logs)

            if pod.get("status") in {"CrashLoopBackOff", "Error", "OOMKilled", "Failed"}:
                previous_logs = self._fetch_logs(name, namespace, previous=True)
                if previous_logs:
                    previous_logs["source"] = "previous_container"
                    logs.append(previous_logs)

        return {
            "collected_for": collected_for,
            "logs": logs,
            "summary": f"Collected logs for {len(collected_for)} problematic pod(s)",
        }

    def _fetch_logs(
        self, pod_name: str, namespace: str, *, previous: bool
    ) -> dict | None:
        args = [
            "logs",
            pod_name,
            "-n",
            namespace,
            f"--tail={MAX_TAIL_LINES}",
        ]
        if previous:
            args.append("--previous")

        result = self.executor.run(args, timeout=30)
        if not result.success or not result.stdout.strip():
            return None

        raw_lines = result.stdout.splitlines()
        highlights = [line for line in raw_lines if LOG_KEYWORDS.search(line)]
        excerpt_lines = highlights[:MAX_HIGHLIGHT_LINES] if highlights else raw_lines[-15:]
        excerpt = "\n".join(excerpt_lines)[:MAX_EXCERPT_CHARS]

        return {
            "pod": pod_name,
            "namespace": namespace,
            "source": "current_container" if not previous else "previous_container",
            "line_count": len(raw_lines),
            "highlights": highlights[:MAX_HIGHLIGHT_LINES],
            "log_excerpt": excerpt,
        }
