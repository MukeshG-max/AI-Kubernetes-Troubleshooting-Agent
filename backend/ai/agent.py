from loguru import logger

from ai.confidence_engine import ConfidenceEngine
from ai.fix_recommendation import FixRecommendationEngine
from ai.llm_client import LLMClientError
from ai.root_cause_analyzer import RootCauseAnalyzer


class KubernetesAgent:
    """Senior Kubernetes SRE agent for root cause analysis and fix recommendations."""

    def __init__(
        self,
        root_cause_analyzer: RootCauseAnalyzer | None = None,
        fix_engine: FixRecommendationEngine | None = None,
        confidence_engine: ConfidenceEngine | None = None,
    ) -> None:
        self.root_cause_analyzer = root_cause_analyzer or RootCauseAnalyzer()
        self.fix_engine = fix_engine or FixRecommendationEngine()
        self.confidence_engine = confidence_engine or ConfidenceEngine()

    def diagnose(self, investigation: dict) -> dict:
        logger.info("Starting AI diagnosis")

        raw_diagnosis = self.root_cause_analyzer.analyze(investigation)
        enriched_diagnosis = self.fix_engine.enrich(raw_diagnosis, investigation)
        final_diagnosis = self.confidence_engine.score(investigation, enriched_diagnosis)

        logger.info(
            "AI diagnosis complete (confidence: {}%)",
            final_diagnosis.get("confidence"),
        )
        return final_diagnosis


def analyze_cluster_state(investigation: dict) -> dict:
    return KubernetesAgent().diagnose(investigation)


def generate_diagnosis(investigation: dict) -> dict:
    return KubernetesAgent().diagnose(investigation)
