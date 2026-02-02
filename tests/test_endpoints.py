"""
Comprehensive endpoint tests for Smart Router Service.

This module tests all three API endpoints (ASR, TTS, NMT) with both user tiers
and verifies routing constraints functionality.
"""
import pytest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# =============================================================================
# ASR Endpoint Tests
# =============================================================================

class TestASREndpoint:
    """Tests for ASR (Automatic Speech Recognition) inference endpoint."""
    
    def test_asr_inference_free_tier(self, test_client, asr_free_request):
        """
        Test ASR inference with FREE tier.
        
        Verifies:
        - Endpoint returns 200 status
        - Response contains result, service_id, and model_id
        - NO metadata for FREE tier users
        """
        response = test_client.post("/api/v1/asr/inference", json=asr_free_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify required fields
        assert "result" in data
        assert "service_id" in data
        assert "model_id" in data
        
        # Verify result content
        assert "transcript" in data["result"]
        assert "confidence" in data["result"]
        assert "language" in data["result"]
        
        # FREE tier should NOT have metadata (field may exist but be None)
        assert data.get("metadata") is None
    
    def test_asr_inference_tenant_paid_tier(self, test_client, asr_tenant_paid_request):
        """
        Test ASR inference with TENANT_PAID tier.
        
        Verifies:
        - Endpoint returns 200 status
        - Response contains result, service_id, and model_id
        - INCLUDES metadata for TENANT_PAID tier users
        - Metadata contains cost, latency_ms, accuracy, and routing_reason
        """
        response = test_client.post("/api/v1/asr/inference", json=asr_tenant_paid_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify required fields
        assert "result" in data
        assert "service_id" in data
        assert "model_id" in data
        
        # TENANT_PAID tier should have metadata
        assert "metadata" in data
        metadata = data["metadata"]
        
        # Verify metadata fields
        assert "cost" in metadata
        assert "latency_ms" in metadata
        assert "accuracy" in metadata
        assert "routing_reason" in metadata
        
        # Verify metadata types and values
        assert isinstance(metadata["cost"], (int, float))
        assert isinstance(metadata["latency_ms"], (int, float))
        assert isinstance(metadata["accuracy"], (int, float))
        assert isinstance(metadata["routing_reason"], str)
        assert metadata["cost"] >= 0
        assert metadata["latency_ms"] >= 0
        assert 0 <= metadata["accuracy"] <= 1
    
    def test_asr_inference_tenant_paid_low_latency(
        self, test_client, asr_tenant_paid_request, routing_constraints_low_latency
    ):
        """
        Test ASR inference with TENANT_PAID tier and low latency preference.
        
        Verifies:
        - Routing reason mentions latency optimization
        """
        request = asr_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_low_latency
        
        response = test_client.post("/api/v1/asr/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention low latency in routing reason
        assert "latency" in routing_reason
    
    def test_asr_inference_tenant_paid_high_accuracy(
        self, test_client, asr_tenant_paid_request, routing_constraints_high_accuracy
    ):
        """
        Test ASR inference with TENANT_PAID tier and high accuracy preference.
        
        Verifies:
        - Routing reason mentions accuracy optimization
        """
        request = asr_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_high_accuracy
        
        response = test_client.post("/api/v1/asr/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention accuracy in routing reason
        assert "accuracy" in routing_reason
    
    def test_asr_inference_tenant_paid_low_cost(
        self, test_client, asr_tenant_paid_request, routing_constraints_low_cost
    ):
        """
        Test ASR inference with TENANT_PAID tier and low cost preference.
        
        Verifies:
        - Routing reason mentions cost optimization
        """
        request = asr_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_low_cost
        
        response = test_client.post("/api/v1/asr/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention cost in routing reason
        assert "cost" in routing_reason
    
    def test_asr_inference_tenant_paid_multiple_constraints(
        self, test_client, asr_tenant_paid_request, routing_constraints_multiple
    ):
        """
        Test ASR inference with TENANT_PAID tier and multiple constraints.
        
        Verifies:
        - Routing reason mentions both latency and accuracy
        """
        request = asr_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_multiple
        
        response = test_client.post("/api/v1/asr/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention both latency and accuracy
        assert "latency" in routing_reason
        assert "accuracy" in routing_reason
    
    def test_asr_inference_invalid_tier(self, test_client):
        """
        Test ASR inference with invalid user tier.
        
        Verifies:
        - Endpoint returns 422 validation error
        """
        invalid_request = {
            "user_tier": "invalid_tier",
            "routing_constraints": {
                "prefer_low_latency": False,
                "prefer_high_accuracy": False,
                "prefer_low_cost": False
            },
            "input": {
                "audioContent": "base64encodedaudio..."
            }
        }
        
        response = test_client.post("/api/v1/asr/inference", json=invalid_request)
        
        assert response.status_code == 422
    
    def test_asr_inference_missing_required_field(self, test_client):
        """
        Test ASR inference with missing required field.
        
        Verifies:
        - Endpoint returns 422 validation error
        """
        incomplete_request = {
            "user_tier": "free",
            "routing_constraints": {
                "prefer_low_latency": False,
                "prefer_high_accuracy": False,
                "prefer_low_cost": False
            }
            # Missing 'input' field
        }
        
        response = test_client.post("/api/v1/asr/inference", json=incomplete_request)
        
        assert response.status_code == 422


# =============================================================================
# TTS Endpoint Tests
# =============================================================================

class TestTTSEndpoint:
    """Tests for TTS (Text-to-Speech) inference endpoint."""
    
    def test_tts_inference_free_tier(self, test_client, tts_free_request):
        """
        Test TTS inference with FREE tier.
        
        Verifies:
        - Endpoint returns 200 status
        - Response contains result, service_id, and model_id
        - NO metadata for FREE tier users
        """
        response = test_client.post("/api/v1/tts/inference", json=tts_free_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify required fields
        assert "result" in data
        assert "service_id" in data
        assert "model_id" in data
        
        # Verify result content
        assert "audio_url" in data["result"]
        assert "duration_seconds" in data["result"]
        assert "format" in data["result"]
        
        # FREE tier should NOT have metadata (field may exist but be None)
        assert data.get("metadata") is None
    
    def test_tts_inference_tenant_paid_tier(self, test_client, tts_tenant_paid_request):
        """
        Test TTS inference with TENANT_PAID tier.
        
        Verifies:
        - Endpoint returns 200 status
        - Response contains result, service_id, and model_id
        - INCLUDES metadata for TENANT_PAID tier users
        - Metadata contains cost, latency_ms, accuracy, and routing_reason
        """
        response = test_client.post("/api/v1/tts/inference", json=tts_tenant_paid_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify required fields
        assert "result" in data
        assert "service_id" in data
        assert "model_id" in data
        
        # TENANT_PAID tier should have metadata
        assert "metadata" in data
        metadata = data["metadata"]
        
        # Verify metadata fields
        assert "cost" in metadata
        assert "latency_ms" in metadata
        assert "accuracy" in metadata
        assert "routing_reason" in metadata
        
        # Verify metadata types and values
        assert isinstance(metadata["cost"], (int, float))
        assert isinstance(metadata["latency_ms"], (int, float))
        assert isinstance(metadata["accuracy"], (int, float))
        assert isinstance(metadata["routing_reason"], str)
        assert metadata["cost"] >= 0
        assert metadata["latency_ms"] >= 0
        assert 0 <= metadata["accuracy"] <= 1
    
    def test_tts_inference_tenant_paid_low_latency(
        self, test_client, tts_tenant_paid_request, routing_constraints_low_latency
    ):
        """
        Test TTS inference with TENANT_PAID tier and low latency preference.
        
        Verifies:
        - Routing reason mentions latency optimization
        """
        request = tts_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_low_latency
        
        response = test_client.post("/api/v1/tts/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention low latency in routing reason
        assert "latency" in routing_reason
    
    def test_tts_inference_tenant_paid_high_accuracy(
        self, test_client, tts_tenant_paid_request, routing_constraints_high_accuracy
    ):
        """
        Test TTS inference with TENANT_PAID tier and high accuracy preference.
        
        Verifies:
        - Routing reason mentions accuracy optimization
        """
        request = tts_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_high_accuracy
        
        response = test_client.post("/api/v1/tts/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention accuracy in routing reason
        assert "accuracy" in routing_reason
    
    def test_tts_inference_tenant_paid_low_cost(
        self, test_client, tts_tenant_paid_request, routing_constraints_low_cost
    ):
        """
        Test TTS inference with TENANT_PAID tier and low cost preference.
        
        Verifies:
        - Routing reason mentions cost optimization
        """
        request = tts_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_low_cost
        
        response = test_client.post("/api/v1/tts/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention cost in routing reason
        assert "cost" in routing_reason
    
    def test_tts_inference_tenant_paid_multiple_constraints(
        self, test_client, tts_tenant_paid_request, routing_constraints_multiple
    ):
        """
        Test TTS inference with TENANT_PAID tier and multiple constraints.
        
        Verifies:
        - Routing reason mentions both latency and accuracy
        """
        request = tts_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_multiple
        
        response = test_client.post("/api/v1/tts/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention both latency and accuracy
        assert "latency" in routing_reason
        assert "accuracy" in routing_reason
    
    def test_tts_inference_invalid_tier(self, test_client):
        """
        Test TTS inference with invalid user tier.
        
        Verifies:
        - Endpoint returns 422 validation error
        """
        invalid_request = {
            "user_tier": "invalid_tier",
            "routing_constraints": {
                "prefer_low_latency": False,
                "prefer_high_accuracy": False,
                "prefer_low_cost": False
            },
            "input": {
                "source": "Hello world"
            }
        }
        
        response = test_client.post("/api/v1/tts/inference", json=invalid_request)
        
        assert response.status_code == 422
    
    def test_tts_inference_missing_required_field(self, test_client):
        """
        Test TTS inference with missing required field.
        
        Verifies:
        - Endpoint returns 422 validation error
        """
        incomplete_request = {
            "user_tier": "free",
            "routing_constraints": {
                "prefer_low_latency": False,
                "prefer_high_accuracy": False,
                "prefer_low_cost": False
            }
            # Missing 'input' field
        }
        
        response = test_client.post("/api/v1/tts/inference", json=incomplete_request)
        
        assert response.status_code == 422


# =============================================================================
# NMT Endpoint Tests
# =============================================================================

class TestNMTEndpoint:
    """Tests for NMT (Neural Machine Translation) inference endpoint."""
    
    def test_nmt_inference_free_tier(self, test_client, nmt_free_request):
        """
        Test NMT inference with FREE tier.
        
        Verifies:
        - Endpoint returns 200 status
        - Response contains result, service_id, and model_id
        - NO metadata for FREE tier users
        """
        response = test_client.post("/api/v1/nmt/inference", json=nmt_free_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify required fields
        assert "result" in data
        assert "service_id" in data
        assert "model_id" in data
        
        # Verify result content
        assert "translated_text" in data["result"]
        assert "source_language" in data["result"]
        assert "target_language" in data["result"]
        assert "confidence" in data["result"]
        
        # FREE tier should NOT have metadata (field may exist but be None)
        assert data.get("metadata") is None
    
    def test_nmt_inference_tenant_paid_tier(self, test_client, nmt_tenant_paid_request):
        """
        Test NMT inference with TENANT_PAID tier.
        
        Verifies:
        - Endpoint returns 200 status
        - Response contains result, service_id, and model_id
        - INCLUDES metadata for TENANT_PAID tier users
        - Metadata contains cost, latency_ms, accuracy, and routing_reason
        """
        response = test_client.post("/api/v1/nmt/inference", json=nmt_tenant_paid_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify required fields
        assert "result" in data
        assert "service_id" in data
        assert "model_id" in data
        
        # TENANT_PAID tier should have metadata
        assert "metadata" in data
        metadata = data["metadata"]
        
        # Verify metadata fields
        assert "cost" in metadata
        assert "latency_ms" in metadata
        assert "accuracy" in metadata
        assert "routing_reason" in metadata
        
        # Verify metadata types and values
        assert isinstance(metadata["cost"], (int, float))
        assert isinstance(metadata["latency_ms"], (int, float))
        assert isinstance(metadata["accuracy"], (int, float))
        assert isinstance(metadata["routing_reason"], str)
        assert metadata["cost"] >= 0
        assert metadata["latency_ms"] >= 0
        assert 0 <= metadata["accuracy"] <= 1
    
    def test_nmt_inference_tenant_paid_low_latency(
        self, test_client, nmt_tenant_paid_request, routing_constraints_low_latency
    ):
        """
        Test NMT inference with TENANT_PAID tier and low latency preference.
        
        Verifies:
        - Routing reason mentions latency optimization
        """
        request = nmt_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_low_latency
        
        response = test_client.post("/api/v1/nmt/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention low latency in routing reason
        assert "latency" in routing_reason
    
    def test_nmt_inference_tenant_paid_high_accuracy(
        self, test_client, nmt_tenant_paid_request, routing_constraints_high_accuracy
    ):
        """
        Test NMT inference with TENANT_PAID tier and high accuracy preference.
        
        Verifies:
        - Routing reason mentions accuracy optimization
        """
        request = nmt_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_high_accuracy
        
        response = test_client.post("/api/v1/nmt/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention accuracy in routing reason
        assert "accuracy" in routing_reason
    
    def test_nmt_inference_tenant_paid_low_cost(
        self, test_client, nmt_tenant_paid_request, routing_constraints_low_cost
    ):
        """
        Test NMT inference with TENANT_PAID tier and low cost preference.
        
        Verifies:
        - Routing reason mentions cost optimization
        """
        request = nmt_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_low_cost
        
        response = test_client.post("/api/v1/nmt/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention cost in routing reason
        assert "cost" in routing_reason
    
    def test_nmt_inference_tenant_paid_multiple_constraints(
        self, test_client, nmt_tenant_paid_request, routing_constraints_multiple
    ):
        """
        Test NMT inference with TENANT_PAID tier and multiple constraints.
        
        Verifies:
        - Routing reason mentions both latency and accuracy
        """
        request = nmt_tenant_paid_request.copy()
        request["routing_constraints"] = routing_constraints_multiple
        
        response = test_client.post("/api/v1/nmt/inference", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "metadata" in data
        routing_reason = data["metadata"]["routing_reason"].lower()
        
        # Should mention both latency and accuracy
        assert "latency" in routing_reason
        assert "accuracy" in routing_reason
    
    def test_nmt_inference_invalid_tier(self, test_client):
        """
        Test NMT inference with invalid user tier.
        
        Verifies:
        - Endpoint returns 422 validation error
        """
        invalid_request = {
            "user_tier": "invalid_tier",
            "routing_constraints": {
                "prefer_low_latency": False,
                "prefer_high_accuracy": False,
                "prefer_low_cost": False
            },
            "input": {
                "source": "Hello world"
            },
            "language": {
                "sourceLanguage": "en",
                "targetLanguage": "hi"
            }
        }
        
        response = test_client.post("/api/v1/nmt/inference", json=invalid_request)
        
        assert response.status_code == 422
    
    def test_nmt_inference_missing_required_field(self, test_client):
        """
        Test NMT inference with missing required field.
        
        Verifies:
        - Endpoint returns 422 validation error
        """
        incomplete_request = {
            "user_tier": "free",
            "routing_constraints": {
                "prefer_low_latency": False,
                "prefer_high_accuracy": False,
                "prefer_low_cost": False
            },
            "language": {
                "sourceLanguage": "en",
                "targetLanguage": "hi"
            }
            # Missing 'input' field
        }
        
        response = test_client.post("/api/v1/nmt/inference", json=incomplete_request)
        
        assert response.status_code == 422
    
    def test_nmt_inference_missing_language(self, test_client):
        """
        Test NMT inference with missing language configuration.
        
        Verifies:
        - Endpoint returns 422 validation error
        """
        incomplete_request = {
            "user_tier": "free",
            "routing_constraints": {
                "prefer_low_latency": False,
                "prefer_high_accuracy": False,
                "prefer_low_cost": False
            },
            "input": {
                "source": "Hello world"
            }
            # Missing 'language' field
        }
        
        response = test_client.post("/api/v1/nmt/inference", json=incomplete_request)
        
        assert response.status_code == 422
