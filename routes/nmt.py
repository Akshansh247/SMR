"""
NMT (Neural Machine Translation) routes for Smart Router Service.

This module provides the API endpoint for NMT inference, routing requests
to the optimal NMT service based on user tier and routing constraints.
"""
import logging
from typing import Dict, Any

from fastapi import APIRouter, HTTPException, status
from pydantic import ValidationError

from models.request_models import NMTInferenceRequest, UserTier
from models.response_models import NMTInferenceResponse, Metadata
from services.routing_service import SimplifiedRoutingService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/nmt", tags=["NMT"])


@router.post("/inference", response_model=NMTInferenceResponse, summary="NMT Inference", description="Translates text between languages using intelligent service routing based on user tier and routing constraints.")
async def nmt_inference(request: NMTInferenceRequest) -> Dict[str, Any]:
    """
    NMT inference endpoint for translating text between languages.
    
    This endpoint accepts text input with source and target language
    specifications and returns the translated text.
    The service selection is based on user tier:
    - FREE users: Round-robin selection for load balancing
    - TENANT_PAID users: Weighted scoring based on routing constraints
    
    Args:
        request: NMTInferenceRequest containing text input, language pair,
                 and routing preferences
        
    Returns:
        NMTInferenceResponse containing:
        - result: Translated text with source/target languages and confidence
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
            task_type="nmt",
            user_tier=request.user_tier,
            constraints=request.routing_constraints
        )
        
        # Generate hardcoded mock NMT result
        result = {
            "translated_text": "This is the translated text.",
            "source_language": request.language.sourceLanguage,
            "target_language": request.language.targetLanguage or "hi",
            "confidence": 0.92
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
            f"NMT inference successful - service: {selection['service_id']}, "
            f"model: {selection['model_id']}, tier: {request.user_tier.value}, "
            f"languages: {request.language.sourceLanguage}->{request.language.targetLanguage or 'hi'}"
        )
        
        return response
        
    except ValidationError as e:
        logger.error(f"Validation error in NMT inference: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid request: {str(e)}"
        )
    except ValueError as e:
        logger.error(f"Service selection error in NMT inference: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in NMT inference: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during NMT inference"
        )
