"""
Mock service data for Smart Router Service.

This module provides in-memory mock data for AI inference services.
It includes services for ASR (Automatic Speech Recognition), TTS (Text-to-Speech),
and NMT (Neural Machine Translation) with varying characteristics.

Usage:
    from models.mock_services import ASR_SERVICES, TTS_SERVICES, NMT_SERVICES
    from models.mock_services import get_all_services, get_services_by_task_type
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class MockService(BaseModel):
    """Mock service configuration for routing decisions.
    
    This model represents a single AI inference service with its
    performance characteristics and capabilities.
    
    Attributes:
        service_id: Unique identifier for the service
        model_id: Identifier for the AI model used
        cost_per_request: Cost in USD per inference request
        avg_latency_ms: Average response time in milliseconds
        accuracy_score: Model accuracy score (0.0 to 1.0)
        task_type: Type of AI task ("asr", "tts", or "nmt")
        endpoint: Service endpoint URL
        supported_languages: List of supported language codes
        description: Human-readable description of the service
    """
    service_id: str = Field(..., description="Unique service identifier")
    model_id: str = Field(..., description="Model identifier")
    cost_per_request: float = Field(..., ge=0.0, description="Cost per request in USD")
    avg_latency_ms: float = Field(..., ge=0.0, description="Average latency in milliseconds")
    accuracy_score: float = Field(..., ge=0.0, le=1.0, description="Accuracy score (0.0 to 1.0)")
    task_type: str = Field(..., description="Task type: asr, tts, or nmt")
    endpoint: str = Field(..., description="Service endpoint URL")
    supported_languages: List[str] = Field(default_factory=list, description="Supported language codes")
    description: str = Field(default="", description="Service description")


# =============================================================================
# ASR (Automatic Speech Recognition) Services
# =============================================================================

ASR_SERVICES: List[MockService] = [
    MockService(
        service_id="asr-service-1",
        model_id="whisper-large-v3",
        cost_per_request=0.005,
        avg_latency_ms=180.0,
        accuracy_score=0.95,
        task_type="asr",
        endpoint="http://asr-service-1:8080",
        supported_languages=["en", "es", "fr", "de", "it", "pt", "nl", "pl", "ja", "zh"],
        description="High-accuracy Whisper model, best for quality but slower"
    ),
    MockService(
        service_id="asr-service-2",
        model_id="whisper-base",
        cost_per_request=0.002,
        avg_latency_ms=85.0,
        accuracy_score=0.88,
        task_type="asr",
        endpoint="http://asr-service-2:8080",
        supported_languages=["en", "es", "fr", "de", "it", "pt"],
        description="Balanced Whisper model, good trade-off between speed and accuracy"
    ),
    MockService(
        service_id="asr-service-3",
        model_id="whisper-tiny",
        cost_per_request=0.001,
        avg_latency_ms=45.0,
        accuracy_score=0.78,
        task_type="asr",
        endpoint="http://asr-service-3:8080",
        supported_languages=["en", "es", "fr"],
        description="Fast, low-cost Whisper model for simple use cases"
    ),
    MockService(
        service_id="asr-service-4",
        model_id="wav2vec2-large",
        cost_per_request=0.004,
        avg_latency_ms=120.0,
        accuracy_score=0.91,
        task_type="asr",
        endpoint="http://asr-service-4:8080",
        supported_languages=["en", "de", "fr", "es"],
        description="Facebook Wav2Vec 2.0, optimized for European languages"
    ),
    MockService(
        service_id="asr-service-5",
        model_id="conformer-ctc",
        cost_per_request=0.003,
        avg_latency_ms=95.0,
        accuracy_score=0.89,
        task_type="asr",
        endpoint="http://asr-service-5:8080",
        supported_languages=["en", "zh", "ja", "ko"],
        description="Google Conformer CTC model, optimized for Asian languages"
    ),
]


# =============================================================================
# TTS (Text-to-Speech) Services
# =============================================================================

TTS_SERVICES: List[MockService] = [
    MockService(
        service_id="tts-service-1",
        model_id="coqui-tts-v1",
        cost_per_request=0.003,
        avg_latency_ms=90.0,
        accuracy_score=0.87,
        task_type="tts",
        endpoint="http://tts-service-1:8080",
        supported_languages=["en", "es", "fr", "de", "it"],
        description="Coqui TTS with natural-sounding voices, balanced performance"
    ),
    MockService(
        service_id="tts-service-2",
        model_id="fastpitch-hifigan",
        cost_per_request=0.002,
        avg_latency_ms=55.0,
        accuracy_score=0.85,
        task_type="tts",
        endpoint="http://tts-service-2:8080",
        supported_languages=["en", "es", "de"],
        description="FastPitch + HiFi-GAN, optimized for low latency"
    ),
    MockService(
        service_id="tts-service-3",
        model_id="tacotron2-waveglow",
        cost_per_request=0.005,
        avg_latency_ms=140.0,
        accuracy_score=0.92,
        task_type="tts",
        endpoint="http://tts-service-3:8080",
        supported_languages=["en", "fr", "de", "it", "es"],
        description="Tacotron 2 with WaveGlow, highest quality but slower"
    ),
    MockService(
        service_id="tts-service-4",
        model_id="piper-tts",
        cost_per_request=0.001,
        avg_latency_ms=35.0,
        accuracy_score=0.82,
        task_type="tts",
        endpoint="http://tts-service-4:8080",
        supported_languages=["en", "de", "fr", "es", "it", "pt", "pl"],
        description="Piper TTS, fast and cost-effective for simple applications"
    ),
    MockService(
        service_id="tts-service-5",
        model_id="xtts-v2",
        cost_per_request=0.008,
        avg_latency_ms=200.0,
        accuracy_score=0.94,
        task_type="tts",
        endpoint="http://tts-service-5:8080",
        supported_languages=["en", "es", "fr", "de", "it", "pt", "pl", "ar", "cs", "nl"],
        description="XTTS v2 with voice cloning capabilities, premium quality"
    ),
]


# =============================================================================
# NMT (Neural Machine Translation) Services
# =============================================================================

NMT_SERVICES: List[MockService] = [
    MockService(
        service_id="nmt-service-1",
        model_id="nllb-200-distilled-600M",
        cost_per_request=0.002,
        avg_latency_ms=65.0,
        accuracy_score=0.90,
        task_type="nmt",
        endpoint="http://nmt-service-1:8080",
        supported_languages=["en", "es", "fr", "de", "it", "pt", "ar", "hi", "zh", "ja", "ko", "ru"],
        description="NLLB-200 distilled 600M, supports 200+ languages with good quality"
    ),
    MockService(
        service_id="nmt-service-2",
        model_id="m2m-100-418M",
        cost_per_request=0.0015,
        avg_latency_ms=50.0,
        accuracy_score=0.87,
        task_type="nmt",
        endpoint="http://nmt-service-2:8080",
        supported_languages=["en", "es", "fr", "de", "it", "pt", "ar", "hi", "zh", "ja", "ko", "ru", "tr", "vi"],
        description="M2M-100 418M, many-to-many translation with balanced performance"
    ),
    MockService(
        service_id="nmt-service-3",
        model_id="opus-mt-big",
        cost_per_request=0.003,
        avg_latency_ms=80.0,
        accuracy_score=0.92,
        task_type="nmt",
        endpoint="http://nmt-service-3:8080",
        supported_languages=["en", "de", "fr", "es", "it", "nl", "pl", "ru", "cs"],
        description="OPUS-MT big model, high quality for European language pairs"
    ),
    MockService(
        service_id="nmt-service-4",
        model_id="mbart-large-50",
        cost_per_request=0.004,
        avg_latency_ms=110.0,
        accuracy_score=0.93,
        task_type="nmt",
        endpoint="http://nmt-service-4:8080",
        supported_languages=["en", "ar", "cs", "de", "es", "et", "fi", "fr", "gu", "hi", "it", "ja", "kk", "ko", "lt", "lv", "my", "ne", "nl", "ro", "ru", "si", "tr", "vi", "zh"],
        description="mBART-large-50, best for multilingual translation tasks"
    ),
    MockService(
        service_id="nmt-service-5",
        model_id="helsinki-nlp-opus",
        cost_per_request=0.001,
        avg_latency_ms=40.0,
        accuracy_score=0.84,
        task_type="nmt",
        endpoint="http://nmt-service-5:8080",
        supported_languages=["en", "de", "fr", "es", "it", "fi", "sv", "no", "da"],
        description="Helsinki-NLP OPUS, fast and cost-effective for common pairs"
    ),
]


# =============================================================================
# Combined Service Registry
# =============================================================================

ALL_SERVICES: List[MockService] = ASR_SERVICES + TTS_SERVICES + NMT_SERVICES

# Dictionary lookup for fast access
SERVICES_BY_ID: Dict[str, MockService] = {
    service.service_id: service for service in ALL_SERVICES
}


# =============================================================================
# Helper Functions
# =============================================================================

def get_all_services() -> List[MockService]:
    """Get all available mock services.
    
    Returns:
        List of all mock services across all task types.
    """
    return ALL_SERVICES.copy()


def get_services_by_task_type(task_type: str) -> List[MockService]:
    """Get services filtered by task type.
    
    Args:
        task_type: The task type to filter by ("asr", "tts", or "nmt")
        
    Returns:
        List of mock services matching the task type.
    """
    task_type_lower = task_type.lower()
    if task_type_lower == "asr":
        return ASR_SERVICES.copy()
    elif task_type_lower == "tts":
        return TTS_SERVICES.copy()
    elif task_type_lower == "nmt":
        return NMT_SERVICES.copy()
    else:
        return []


def get_service_by_id(service_id: str) -> Optional[MockService]:
    """Get a specific service by its ID.
    
    Args:
        service_id: The unique service identifier
        
    Returns:
        The mock service if found, None otherwise.
    """
    return SERVICES_BY_ID.get(service_id)


def get_services_by_language(task_type: str, language: str) -> List[MockService]:
    """Get services that support a specific language.
    
    Args:
        task_type: The task type ("asr", "tts", or "nmt")
        language: The language code to check (e.g., "en", "es")
        
    Returns:
        List of mock services supporting the language.
    """
    services = get_services_by_task_type(task_type)
    language_lower = language.lower()
    return [
        service for service in services
        if language_lower in [lang.lower() for lang in service.supported_languages]
    ]


def get_service_summary() -> Dict[str, Any]:
    """Get a summary of all available services.
    
    Returns:
        Dictionary with service counts and statistics.
    """
    return {
        "total_services": len(ALL_SERVICES),
        "asr_services": len(ASR_SERVICES),
        "tts_services": len(TTS_SERVICES),
        "nmt_services": len(NMT_SERVICES),
        "service_ids": [s.service_id for s in ALL_SERVICES],
        "avg_cost": sum(s.cost_per_request for s in ALL_SERVICES) / len(ALL_SERVICES),
        "avg_latency": sum(s.avg_latency_ms for s in ALL_SERVICES) / len(ALL_SERVICES),
        "avg_accuracy": sum(s.accuracy_score for s in ALL_SERVICES) / len(ALL_SERVICES),
    }
