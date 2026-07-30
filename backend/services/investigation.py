from loguru import logger

from kubernetes.deployment_inspector import DeploymentInspector
from kubernetes.events_analyzer import EventsAnalyzer
from kubernetes.kubectl_executor import KubectlExecutor
from kubernetes.logs_collector import LogsCollector
from kubernetes.network_inspector import NetworkInspector
from kubernetes.pod_inspector import PodInspector


class InvestigationService:
    """Orchestrate Kubernetes evidence collection like a junior DevOps engineer."""

    def __init__(self, executor: KubectlExecutor | None = None) -> None:
        self.executor = executor or KubectlExecutor()
        self.pod_inspector = PodInspector(self.executor)
        self.logs_collector = LogsCollector(self.executor)
        self.events_analyzer = EventsAnalyzer(self.executor)
        self.deployment_inspector = DeploymentInspector(self.executor)
        self.network_inspector = NetworkInspector(self.executor)

    def run(self) -> dict:
        logger.info("Starting Kubernetes investigation")

        pods = self.pod_inspector.inspect()
        logger.info("Pod inspection complete: {}", pods.get("summary"))

        logs = self.logs_collector.collect(pods.get("problematic_pods", []))
        logger.info("Log collection complete: {}", logs.get("summary"))

        events = self.events_analyzer.analyze()
        logger.info("Event analysis complete: {}", events.get("summary"))

        deployments = self.deployment_inspector.inspect()
        logger.info("Deployment inspection complete: {}", deployments.get("summary"))

        network = self.network_inspector.inspect()
        logger.info("Network inspection complete: {}", network.get("summary"))

        investigation = {
            "pods": pods,
            "logs": logs,
            "events": events,
            "deployments": deployments,
            "network": network,
        }

        logger.info("Kubernetes investigation finished")
        return investigation


def run_investigation() -> dict:
    return InvestigationService().run()
