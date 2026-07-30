from kubernetes.pod_inspector import PodInspector
from kubernetes.events_analyzer import EventsAnalyzer
from kubernetes.logs_collector import LogsCollector


def inspect_pods() -> dict:
    return PodInspector().inspect()


def inspect_events() -> dict:
    return EventsAnalyzer().analyze()


def inspect_logs(problematic_pods: list[dict] | None = None) -> dict:
    return LogsCollector().collect(problematic_pods or [])
