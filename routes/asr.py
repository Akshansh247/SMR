"""
ASR (Automatic Speech Recognition) routes for Smart Router Service.

This module provides the API endpoint for ASR inference, routing requests
to the optimal ASR service based on user tier and routing constraints.
"""
import logging
from typing import Dict, Any

from fastapi import APIRouter, HTTPException, status
from pydantic import ValidationError

from models.request_models import ASRInferenceRequest, UserTier
from models.response_models import ASRInferenceResponse, Metadata
from services.routing_service import SimplifiedRoutingService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/asr", tags=["ASR"])


@router.post("/inference", response_model=ASRInferenceResponse, summary="ASR Inference", description="Converts audio input to text using intelligent service routing based on user tier and routing constraints.")
async def asr_inference(request: ASRInferenceRequest) -> Dict[str, Any]:
    """
    ASR inference endpoint for converting audio to text.
    
    This endpoint accepts audio input and returns a transcription result.
    The service selection is based on user tier:
    - FREE users: Round-robin selection for load balancing
    - TENANT_PAID users: Weighted scoring based on routing constraints
    
    Args:
        request: ASRInferenceRequest containing audio input and routing preferences
        
    Returns:
        ASRInferenceResponse containing:
        - result: Transcription with text, confidence, and language
        - service_id: ID of the selected service
        - model_id: ID of the model used
        - metadata: Detailed routing info (TENANT_PAID tier only)
        
    Raises:
        HTTPException: If validation fails or no services are available
    """
    try:
        # Initialize routing service
        routing_service = SimplifiedRoutingService()
        
        # Select service based on task type, user tier, and constraints
        selection = routing_service.select_service(
            task_type="asr",
            user_tier=request.user_tier,
            constraints=request.routing_constraints
        )
        
        # Generate hardcoded mock ASR result
        result = {
            "transcript": "This is a sample transcription.",
            "confidence": 0.95,
            "language": "en"
        }
        
        # Build response
        response: Dict[str, Any] = {
            "result": result,
            "service_id": selection["service_id"],
            "model_id": selection["model_id"]
        }
        
        # Include metadata only for TENANT_PAID users
        if request.user_tier == UserTier.TENANT_PAID:
            response["metadata"] = Metadata(
                cost=selection["cost"],
                latency_ms=selection["latency_ms"],
                accuracy=selection["accuracy"],
                routing_reason=selection["routing_reason"]
            )
        
        logger.info(
            f"ASR inference successful - service: {selection['service_id']}, "
            f"model: {selection['model_id']}, tier: {request.user_tier.value}"
        )
        
        return response
        
    except ValidationError as e:
        logger.error(f"Validation error in ASR inference: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid request: {str(e)}"
        )
    except ValueError as e:
        logger.error(f"Service selection error in ASR inference: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in ASR inference: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during ASR inference"
        )
