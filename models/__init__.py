"""
Smart Router Service Models Package

This package contains all Pydantic models and SQLAlchemy ORM models
for the Smart Router microservice.
"""

from models.database_models import (
    POCBase,
    UserTierDB,
    ServiceMetricsDB,
    RoutingLogDB,
    UserTier
)
# Alias for backward compatibility
Base = POCBase

# Request models
from models.request_models import (
    SmartRouterRequest,
    RoutingConfig,
    TaskType,
    LanguageConfig,
    AudioInput,
    TextInput,
    # New simplified API models
    UserTier as UserTierEnum,
    RoutingConstraints,
    ASRInferenceRequest,
    TTSInferenceRequest,
    NMTInferenceRequest,
)

# Response models
from models.response_models import (
    SmartRouterResponse,
    RoutingDecision,
    ServiceInfo,
    HealthResponse,
    ErrorResponse,
    # New simplified API models
    Metadata,
    ASRInferenceResponse,
    TTSInferenceResponse,
    NMTInferenceResponse,
)

# Auth models
from models.auth_models import (
    AuthBase,
    UserDB,
    ApiKeyDB
)

# Mock services
from models.mock_services import (
    MockService,
    ASR_SERVICES,
    TTS_SERVICES,
    NMT_SERVICES,
    ALL_SERVICES,
    SERVICES_BY_ID,
    get_all_services,
    get_services_by_task_type,
    get_service_by_id,
    get_services_by_language,
    get_service_summary,
)

__all__ = [
    # Database models
    "POCBase",
    "Base",
    "UserTierDB",
    "ServiceMetricsDB",
    "RoutingLogDB",
    "UserTier",
    # Request models (legacy)
    "SmartRouterRequest",
    "RoutingConfig",
    "TaskType",
    "LanguageConfig",
    "AudioInput",
    "TextInput",
    # Request models (new simplified API)
    "UserTierEnum",
    "RoutingConstraints",
    "ASRInferenceRequest",
    "TTSInferenceRequest",
    "NMTInferenceRequest",
    # Response models (legacy)
    "SmartRouterResponse",
    "RoutingDecision",
    "ServiceInfo",
    "HealthResponse",
    "ErrorResponse",
    # Response models (new simplified API)
    "Metadata",
    "ASRInferenceResponse",
    "TTSInferenceResponse",
    "NMTInferenceResponse",
    # Auth models
    "AuthBase",
    "UserDB",
    "ApiKeyDB",
    # Mock services
    "MockService",
    "ASR_SERVICES",
    "TTS_SERVICES",
    "NMT_SERVICES",
    "ALL_SERVICES",
    "SERVICES_BY_ID",
    "get_all_services",
    "get_services_by_task_type",
    "get_service_by_id",
    "get_services_by_language",
    "get_service_summary",
]
