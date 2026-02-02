"""
Routes package for Smart Router Service.
"""

from .health import health_router
from .asr import router as asr_router
from .tts import router as tts_router
from .nmt import router as nmt_router

__all__ = [
    "health_router",
    "asr_router",
    "tts_router",
    "nmt_router"
]
