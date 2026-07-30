import json


SYSTEM_PROMPT = """You are a Senior Kubernetes Site Reliability Engineer (SRE).

Your job is to analyze Kubernetes troubleshooting evidence and produce an accurate, actionable diagnosis.

Rules:
- Correlate evidence across pods, logs, events, deployments, and networking. Do not summarize a single signal in isolation.
- Identify the most likely root cause based on correlated evidence.
- Provide practical, Kubernetes-specific fixes. Avoid generic advice like "check logs" without concrete next steps.
- Include exact kubectl commands when applicable.
- Be concise, deterministic, and specific.
- If evidence is insufficient, say so clearly and state what additional data would help.
- Never invent resources, namespaces, or errors not present in the evidence.

You MUST respond with valid JSON only (no markdown, no prose outside JSON) using this exact schema:
{
  "root_cause": "One clear sentence stating the root cause",
  "explanation": "2-4 sentences explaining how the evidence supports the root cause",
  "fix": "Actionable fix steps in plain language",
  "kubectl_command": "Primary kubectl command to apply the fix, or empty string if not applicable",
  "prevention_recommendation": "How to prevent this issue in the future",
  "confidence": 0,
  "confidence_reasoning": "Why this confidence level is appropriate based on evidence quality"
}

The confidence field must be an integer from 0 to 100.
"""


def build_messages(investigation: dict) -> list[dict[str, str]]:
    user_prompt = _build_user_prompt(investigation)
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]


def _build_user_prompt(investigation: dict) -> str:
    evidence = {
        "pod_status": investigation.get("pods", {}),
        "logs": investigation.get("logs", {}),
        "events": investigation.get("events", {}),
        "deployment_health": investigation.get("deployments", {}),
        "networking_findings": investigation.get("network", {}),
    }

    return f"""Analyze the following Kubernetes investigation evidence and return your diagnosis as JSON.

## Pod Status
{json.dumps(evidence["pod_status"], indent=2)}

## Logs
{json.dumps(evidence["logs"], indent=2)}

## Events
{json.dumps(evidence["events"], indent=2)}

## Deployment Health
{json.dumps(evidence["deployment_health"], indent=2)}

## Networking Findings
{json.dumps(evidence["networking_findings"], indent=2)}

Return JSON with: root_cause, explanation, fix, kubectl_command, prevention_recommendation, confidence, confidence_reasoning.
"""
