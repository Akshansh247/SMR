"""
Pytest configuration and fixtures for Smart Router Service tests.

This module provides fixtures for testing the simplified smart-router service.
Since the service uses mock data (no database), fixtures are minimal.
"""
import pytest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def test_client():
    """
    Create a FastAPI TestClient for endpoint testing.
    
    Returns:
        TestClient: Configured test client for making HTTP requests
    """
    return TestClient(app)


@pytest.fixture
def asr_free_request():
    """
    Sample ASR inference request for FREE tier user.
    
    Returns:
        dict: Valid ASR request payload for free tier
    """
    return {
        "user_tier": "free",
        "routing_constraints": {
            "prefer_low_latency": False,
            "prefer_high_accuracy": False,
            "prefer_low_cost": False
        },
        "input": {
            "audioContent": "base64encodedaudio...",
            "audioUri": None
        }
    }


@pytest.fixture
def asr_tenant_paid_request():
    """
    Sample ASR inference request for TENANT_PAID tier user.
    
    Returns:
        dict: Valid ASR request payload for tenant_paid tier
    """
    return {
        "user_tier": "tenant_paid",
        "routing_constraints": {
            "prefer_low_latency": False,
            "prefer_high_accuracy": False,
            "prefer_low_cost": False
        },
        "input": {
            "audioContent": "base64encodedaudio...",
            "audioUri": None
        }
    }


@pytest.fixture
def tts_free_request():
    """
    Sample TTS inference request for FREE tier user.
    
    Returns:
        dict: Valid TTS request payload for free tier
    """
    return {
        "user_tier": "free",
        "routing_constraints": {
            "prefer_low_latency": False,
            "prefer_high_accuracy": False,
            "prefer_low_cost": False
        },
        "input": {
            "source": "Hello, this is a test message for text to speech."
        }
    }


@pytest.fixture
def tts_tenant_paid_request():
    """
    Sample TTS inference request for TENANT_PAID tier user.
    
    Returns:
        dict: Valid TTS request payload for tenant_paid tier
    """
    return {
        "user_tier": "tenant_paid",
        "routing_constraints": {
            "prefer_low_latency": False,
            "prefer_high_accuracy": False,
            "prefer_low_cost": False
        },
        "input": {
            "source": "Hello, this is a test message for text to speech."
        }
    }


@pytest.fixture
def nmt_free_request():
    """
    Sample NMT inference request for FREE tier user.
    
    Returns:
        dict: Valid NMT request payload for free tier
    """
    return {
        "user_tier": "free",
        "routing_constraints": {
            "prefer_low_latency": False,
            "prefer_high_accuracy": False,
            "prefer_low_cost": False
        },
        "input": {
            "source": "Hello, how are you?"
        },
        "language": {
            "sourceLanguage": "en",
            "targetLanguage": "hi"
        }
    }


@pytest.fixture
def nmt_tenant_paid_request():
    """
    Sample NMT inference request for TENANT_PAID tier user.
    
    Returns:
        dict: Valid NMT request payload for tenant_paid tier
    """
    return {
        "user_tier": "tenant_paid",
        "routing_constraints": {
            "prefer_low_latency": False,
            "prefer_high_accuracy": False,
            "prefer_low_cost": False
        },
        "input": {
            "source": "Hello, how are you?"
        },
        "language": {
            "sourceLanguage": "en",
            "targetLanguage": "hi"
        }
    }


@pytest.fixture
def routing_constraints_low_latency():
    """
    Routing constraints prioritizing low latency.
    
    Returns:
        dict: Constraints with prefer_low_latency=True
    """
    return {
        "prefer_low_latency": True,
        "prefer_high_accuracy": False,
        "prefer_low_cost": False
    }


@pytest.fixture
def routing_constraints_high_accuracy():
    """
    Routing constraints prioritizing high accuracy.
    
    Returns:
        dict: Constraints with prefer_high_accuracy=True
    """
    return {
        "prefer_low_latency": False,
        "prefer_high_accuracy": True,
        "prefer_low_cost": False
    }


@pytest.fixture
def routing_constraints_low_cost():
    """
    Routing constraints prioritizing low cost.
    
    Returns:
        dict: Constraints with prefer_low_cost=True
    """
    return {
        "prefer_low_latency": False,
        "prefer_high_accuracy": False,
        "prefer_low_cost": True
    }


@pytest.fixture
def routing_constraints_multiple():
    """
    Routing constraints with multiple preferences.
    
    Returns:
        dict: Constraints with multiple preferences set
    """
    return {
        "prefer_low_latency": True,
        "prefer_high_accuracy": True,
        "prefer_low_cost": False
    }
