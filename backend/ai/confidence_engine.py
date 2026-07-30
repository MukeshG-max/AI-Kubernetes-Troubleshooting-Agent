class ConfidenceEngine:
    """Score diagnosis confidence using evidence strength and LLM output."""

    def score(self, investigation: dict, diagnosis: dict) -> dict:
        llm_confidence = self._normalize_confidence(diagnosis.get("confidence", 50))
        evidence_score = self._evidence_strength(investigation)
        blended_confidence = round((llm_confidence * 0.7) + (evidence_score * 0.3))

        reasoning_parts = []
        llm_reasoning = (diagnosis.get("confidence_reasoning") or "").strip()
        if llm_reasoning:
            reasoning_parts.append(llm_reasoning)

        evidence_reasoning = self._evidence_reasoning(investigation, evidence_score)
        if evidence_reasoning:
            reasoning_parts.append(evidence_reasoning)

        return {
            **diagnosis,
            "confidence": blended_confidence,
            "confidence_reasoning": " ".join(reasoning_parts).strip(),
        }

    def _evidence_strength(self, investigation: dict) -> int:
        score = 30

        pods = investigation.get("pods", {})
        problematic_pods = pods.get("problematic_pods", [])
        if problematic_pods:
            score += 20

        logs = investigation.get("logs", {})
        if logs.get("logs"):
            score += 15

        events = investigation.get("events", {})
        if events.get("findings"):
            score += 15

        deployments = investigation.get("deployments", {})
        if deployments.get("unhealthy_deployments"):
            score += 10

        network = investigation.get("network", {})
        if network.get("issues"):
            score += 10

        if pods.get("healthy") is True and not events.get("findings"):
            score = max(score - 20, 10)

        return min(score, 100)

    def _evidence_reasoning(self, investigation: dict, evidence_score: int) -> str:
        signals: list[str] = []

        if investigation.get("pods", {}).get("problematic_pods"):
            signals.append("problematic pod state detected")
        if investigation.get("logs", {}).get("logs"):
            signals.append("relevant log excerpts available")
        if investigation.get("events", {}).get("findings"):
            signals.append("warning/failure events present")
        if investigation.get("deployments", {}).get("unhealthy_deployments"):
            signals.append("deployment health issues detected")
        if investigation.get("network", {}).get("issues"):
            signals.append("networking issues detected")

        if not signals:
            return "Low evidence density; confidence adjusted downward."

        level = "High" if evidence_score >= 75 else "Moderate" if evidence_score >= 50 else "Limited"
        return f"{level} evidence strength because: {', '.join(signals)}."

    def _normalize_confidence(self, value: object) -> int:
        try:
            confidence = int(float(value))
        except (TypeError, ValueError):
            return 50
        return max(0, min(100, confidence))
