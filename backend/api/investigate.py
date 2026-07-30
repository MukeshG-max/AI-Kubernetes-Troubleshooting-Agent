from fastapi import APIRouter, HTTPException
from loguru import logger

from ai.agent import KubernetesAgent
from ai.llm_client import LLMClientError
from models.schemas import DiagnosisPayload, InvestigationPayload, InvestigationResponse
from services.investigation import run_investigation

router = APIRouter(tags=["investigation"])


@router.post("/investigate", response_model=InvestigationResponse)
def investigate_cluster() -> InvestigationResponse:
    try:
        investigation_data = run_investigation()
    except FileNotFoundError as exc:
        logger.error("Investigation failed: {}", exc)
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected investigation failure")
        raise HTTPException(
            status_code=500,
            detail=f"Investigation failed: {exc}",
        ) from exc

    try:
        diagnosis_data = KubernetesAgent().diagnose(investigation_data)
    except LLMClientError as exc:
        logger.error("AI diagnosis failed: {}", exc)
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected AI diagnosis failure")
        raise HTTPException(
            status_code=500,
            detail=f"AI diagnosis failed: {exc}",
        ) from exc

    return InvestigationResponse(
        status="success",
        investigation=InvestigationPayload(**investigation_data),
        diagnosis=DiagnosisPayload(**diagnosis_data),
    )
