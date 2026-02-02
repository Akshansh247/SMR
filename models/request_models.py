"""
Pydantic request models for Smart Router Service.

This module contains request models for the simplified smart-router API.
All models use Pydantic v2 syntax.
"""

from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class TaskType(str, Enum):
    """Supported task types for routing."""
    ASR = "asr"
    TTS = "tts"
    NMT = "nmt"
    NER = "ner"
    LLM = "llm"
    LANGUAGE_DETECTION = "language-detection"
    SPEAKER_DIARIZATION = "speaker-diarization"
    PIPELINE = "pipeline"


class UserTier(str, Enum):
    """User tier types for routing decisions.
    
    - free: Free tier users with basic routing
    - tenant_paid: Paid tenant users with advanced routing and metadata
    """
    FREE = "free"
    TENANT_PAID = "tenant_paid"


class RoutingConstraints(BaseModel):
    """Routing constraints for inference requests.
    
    These constraints help the router select the optimal service based on
    user preferences. Multiple constraints can be specified, and the router
    will balance them according to their priorities.
    
    Attributes:
        prefer_low_latency: Prioritize services with lower response times
        prefer_high_accuracy: Prioritize services with higher accuracy scores
        prefer_low_cost: Prioritize services with lower per-request costs
    """
    prefer_low_latency: bool = Field(
        default=False,
        description="Prioritize services with lower response times"
    )
    prefer_high_accuracy: bool = Field(
        default=False,
        description="Prioritize services with higher accuracy scores"
    )
    prefer_low_cost: bool = Field(
        default=False,
        description="Prioritize services with lower per-request costs"
    )


class LanguageConfig(BaseModel):
    """Language configuration for inference requests."""
    sourceLanguage: str = Field(..., description="Source language code (ISO 639-1)")
    targetLanguage: Optional[str] = Field(None, description="Target language code for translation tasks")


class RoutingConfig(BaseModel):
    """Routing configuration for smart router."""
    taskType: TaskType = Field(..., description="Type of AI task")
    language: LanguageConfig = Field(..., description="Language configuration")
    preferLowLatency: bool = Field(default=False, description="Prefer low latency over cost")
    preferLowCost: bool = Field(default=False, description="Prefer low cost over latency")


class AudioInput(BaseModel):
    """Audio input for ASR/speaker-diarization tasks."""
    audioUri: Optional[str] = Field(None, description="URI of audio file")
    audioContent: Optional[str] = Field(None, description="Base64 encoded audio content")


class TextInput(BaseModel):
    """Text input for NMT/TTS/NER/LLM tasks."""
    source: str = Field(..., description="Source text")


class ASRInferenceRequest(BaseModel):
    """Request model for Automatic Speech Recognition (ASR) inference.
    
    This model represents a request to convert audio content to text.
    
    Attributes:
        user_tier: The user's tier level (free or tenant_paid)
        routing_constraints: Optional constraints for service selection
        input: Audio content for transcription (base64 encoded or URI)
    """
    user_tier: UserTier = Field(
        ...,
        description="User tier level affecting routing strategy and metadata availability"
    )
    routing_constraints: Optional[RoutingConstraints] = Field(
        default=None,
        description="Optional routing constraints for service selection"
    )
    input: AudioInput = Field(
        ...,
        description="Audio content to transcribe (base64 encoded or URI)"
    )


class TTSInferenceRequest(BaseModel):
    """Request model for Text-to-Speech (TTS) inference.
    
    This model represents a request to convert text to audio content.
    
    Attributes:
        user_tier: The user's tier level (free or tenant_paid)
        routing_constraints: Optional constraints for service selection
        input: Text content to synthesize into speech
    """
    user_tier: UserTier = Field(
        ...,
        description="User tier level affecting routing strategy and metadata availability"
    )
    routing_constraints: Optional[RoutingConstraints] = Field(
        default=None,
        description="Optional routing constraints for service selection"
    )
    input: TextInput = Field(
        ...,
        description="Text content to synthesize into speech"
    )


class NMTInferenceRequest(BaseModel):
    """Request model for Neural Machine Translation (NMT) inference.
    
    This model represents a request to translate text from one language to another.
    
    Attributes:
        user_tier: The user's tier level (free or tenant_paid)
        routing_constraints: Optional constraints for service selection
        input: Text content to translate along with language pair specification
    """
    user_tier: UserTier = Field(
        ...,
        description="User tier level affecting routing strategy and metadata availability"
    )
    routing_constraints: Optional[RoutingConstraints] = Field(
        default=None,
        description="Optional routing constraints for service selection"
    )
    input: TextInput = Field(
        ...,
        description="Text content to translate"
    )
    language: LanguageConfig = Field(
        ...,
        description="Source and target language configuration"
    )


class SmartRouterRequest(BaseModel):
    """Main request model for smart router (legacy format).
    
    Kept for backward compatibility. New code should use task-specific
    request models (ASRInferenceRequest, TTSInferenceRequest, NMTInferenceRequest).
    """
    config: RoutingConfig = Field(..., description="Routing configuration")
    # Flexible input that can be audio or text depending on task type
    audio: Optional[List[AudioInput]] = Field(None, description="Audio inputs for ASR tasks")
    input: Optional[List[TextInput]] = Field(None, description="Text inputs for NMT/TTS/NER/LLM tasks")
    
    # Additional options
    options: Optional[Dict[str, Any]] = Field(None, description="Additional task-specific options")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "config": {
                    "taskType": "asr",
                    "language": {
                        "sourceLanguage": "en"
                    }
                },
                "audio": [
                    {
                        "audioUri": "https://example.com/audio.wav"
                    }
                ]
            }
        }
    }
