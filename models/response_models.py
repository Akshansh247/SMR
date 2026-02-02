"""
Pydantic response models for Smart Router Service.

This module contains response models for the simplified smart-router API.
All models use Pydantic v2 syntax.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID


class ServiceInfo(BaseModel):
    """Information about the selected service."""
    serviceId: str = Field(..., description="Selected service ID")
    modelId: str = Field(..., description="Model ID used")
    endpoint: str = Field(..., description="Service endpoint")
    estimatedLatencyMs: float = Field(..., description="Estimated latency in milliseconds")
    estimatedCost: float = Field(..., description="Estimated cost per request")


class RoutingDecision(BaseModel):
    """Routing decision details (legacy format)."""
    requestId: UUID = Field(..., description="Unique request ID")
    userTier: str = Field(..., description="User tier (free, paid, tenant_paid)")
    selectedService: ServiceInfo = Field(..., description="Selected service info")
    routingReason: str = Field(..., description="Reason for this routing decision")
    routingLatencyMs: float = Field(..., description="Time taken for routing decision")
    candidateServicesCount: int = Field(..., description="Number of candidate services considered")


class Metadata(BaseModel):
    """Metadata for tenant_paid tier responses.
    
    This metadata provides detailed information about the routing decision
    and service performance metrics. Only available for tenant_paid users.
    
    Attributes:
        cost: The actual cost incurred for this request
        latency_ms: The actual latency in milliseconds
        accuracy: The accuracy score of the selected model (0.0 to 1.0)
        routing_reason: Explanation of why this service was selected
    """
    cost: float = Field(
        ...,
        description="Actual cost incurred for this request in USD",
        ge=0.0
    )
    latency_ms: float = Field(
        ...,
        description="Actual latency in milliseconds",
        ge=0.0
    )
    accuracy: float = Field(
        ...,
        description="Accuracy score of the selected model (0.0 to 1.0)",
        ge=0.0,
        le=1.0
    )
    routing_reason: str = Field(
        ...,
        description="Explanation of why this service was selected"
    )


class ASRInferenceResponse(BaseModel):
    """Response model for ASR (Automatic Speech Recognition) inference.
    
    Contains the transcription result along with service identification.
    Metadata is only included for tenant_paid tier users.
    
    Attributes:
        result: Dictionary containing the transcription output
        service_id: ID of the service that processed the request
        model_id: ID of the model used for inference
        metadata: Optional metadata (tenant_paid tier only)
    """
    result: Dict[str, Any] = Field(
        ...,
        description="Transcription result containing text and optional segments"
    )
    service_id: str = Field(
        ...,
        description="ID of the service that processed the request"
    )
    model_id: str = Field(
        ...,
        description="ID of the model used for inference"
    )
    metadata: Optional[Metadata] = Field(
        default=None,
        description="Detailed metadata (only for tenant_paid tier)"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "result": {
                    "text": "Hello, this is a sample transcription.",
                    "confidence": 0.95,
                    "language": "en"
                },
                "service_id": "asr-service-1",
                "model_id": "whisper-large-v3",
                "metadata": {
                    "cost": 0.005,
                    "latency_ms": 145.3,
                    "accuracy": 0.92,
                    "routing_reason": "Selected for high accuracy based on tenant_paid tier preference"
                }
            }
        }
    }


class TTSInferenceResponse(BaseModel):
    """Response model for TTS (Text-to-Speech) inference.
    
    Contains the synthesized audio result along with service identification.
    Metadata is only included for tenant_paid tier users.
    
    Attributes:
        result: Dictionary containing the audio output (base64 or URI)
        service_id: ID of the service that processed the request
        model_id: ID of the model used for inference
        metadata: Optional metadata (tenant_paid tier only)
    """
    result: Dict[str, Any] = Field(
        ...,
        description="Synthesized audio result containing audio content or URI"
    )
    service_id: str = Field(
        ...,
        description="ID of the service that processed the request"
    )
    model_id: str = Field(
        ...,
        description="ID of the model used for inference"
    )
    metadata: Optional[Metadata] = Field(
        default=None,
        description="Detailed metadata (only for tenant_paid tier)"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "result": {
                    "audioContent": "base64encodedaudiodata...",
                    "contentType": "audio/wav",
                    "duration_ms": 2500
                },
                "service_id": "tts-service-1",
                "model_id": "coqui-tts-v1",
                "metadata": {
                    "cost": 0.003,
                    "latency_ms": 89.5,
                    "accuracy": 0.88,
                    "routing_reason": "Selected for low latency based on routing constraints"
                }
            }
        }
    }


class NMTInferenceResponse(BaseModel):
    """Response model for NMT (Neural Machine Translation) inference.
    
    Contains the translation result along with service identification.
    Metadata is only included for tenant_paid tier users.
    
    Attributes:
        result: Dictionary containing the translated text
        service_id: ID of the service that processed the request
        model_id: ID of the model used for inference
        metadata: Optional metadata (tenant_paid tier only)
    """
    result: Dict[str, Any] = Field(
        ...,
        description="Translation result containing translated text and language pair"
    )
    service_id: str = Field(
        ...,
        description="ID of the service that processed the request"
    )
    model_id: str = Field(
        ...,
        description="ID of the model used for inference"
    )
    metadata: Optional[Metadata] = Field(
        default=None,
        description="Detailed metadata (only for tenant_paid tier)"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "result": {
                    "translation": "Bonjour, comment allez-vous?",
                    "source_language": "en",
                    "target_language": "fr",
                    "confidence": 0.94
                },
                "service_id": "nmt-service-1",
                "model_id": "nllb-200-distilled-600M",
                "metadata": {
                    "cost": 0.002,
                    "latency_ms": 67.2,
                    "accuracy": 0.91,
                    "routing_reason": "Selected for balanced cost and accuracy"
                }
            }
        }
    }


class SmartRouterResponse(BaseModel):
    """Main response model for smart router (legacy format).
    
    Kept for backward compatibility. New code should use task-specific
    response models (ASRInferenceResponse, TTSInferenceResponse, NMTInferenceResponse).
    """
    routingDecision: RoutingDecision = Field(..., description="Routing decision details")
    output: Any = Field(..., description="Inference output from the selected service")
    inferenceLatencyMs: float = Field(..., description="Inference latency in milliseconds")
    totalLatencyMs: float = Field(..., description="Total request latency in milliseconds")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "routingDecision": {
                    "requestId": "550e8400-e29b-41d4-a716-446655440000",
                    "userTier": "paid",
                    "selectedService": {
                        "serviceId": "asr-service-1",
                        "modelId": "whisper-large-v3",
                        "endpoint": "http://asr-service:8087",
                        "estimatedLatencyMs": 150.0,
                        "estimatedCost": 0.005
                    },
                    "routingReason": "Selected based on best cost-to-performance ratio for paid tier",
                    "routingLatencyMs": 5.2,
                    "candidateServicesCount": 5
                },
                "output": {
                    "transcript": "Hello, world!"
                },
                "inferenceLatencyMs": 145.3,
                "totalLatencyMs": 150.5
            }
        }
    }


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    service: str = Field(default="smart-router-service", description="Service name")
    version: str = Field(default="1.0.0", description="Service version")
    redis: str = Field(..., description="Redis connection status")
    postgres: str = Field(..., description="PostgreSQL connection status")
    infrastructureDb: str = Field(..., description="Infrastructure DB connection status")


class ErrorResponse(BaseModel):
    """Error response model."""
    message: str = Field(..., description="Error message")
    code: Optional[str] = Field(None, description="Error code")
    requestId: Optional[str] = Field(None, description="Request ID for tracking")
