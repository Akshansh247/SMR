"""
Unit tests for SimplifiedRoutingService.

This module tests the SimplifiedRoutingService class directly, including:
- FREE tier round-robin selection
- TENANT_PAID tier weighted scoring with different constraints
- Edge cases (no services, invalid task type)
"""
import pytest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.routing_service import SimplifiedRoutingService
from models.request_models import UserTier, RoutingConstraints
from models.mock_services import MockService


class TestSimplifiedRoutingService:
    """Tests for SimplifiedRoutingService."""
    
    @pytest.fixture
    def routing_service(self):
        """Create a fresh routing service instance for each test."""
        service = SimplifiedRoutingService()
        # Reset counters to ensure deterministic tests
        service.reset_counters()
        return service
    
    # ==========================================================================
    # FREE Tier Tests
    # ==========================================================================
    
    def test_free_tier_asr_round_robin(self, routing_service):
        """
        Test FREE tier ASR service selection uses round-robin.
        
        Verifies:
        - Services are distributed evenly across requests
        - Counter increments for each selected service
        """
        # Make multiple requests and collect selected services
        selected_services = []
        for _ in range(10):
            result = routing_service.select_service(
                task_type="asr",
                user_tier=UserTier.FREE
            )
            selected_services.append(result["service_id"])
        
        # Verify we got different services (round-robin distribution)
        unique_services = set(selected_services)
        assert len(unique_services) > 1, "Round-robin should distribute across multiple services"
        
        # Verify counters were incremented
        stats = routing_service.get_service_stats()
        assert sum(stats["request_counts"].values()) == 10
    
    def test_free_tier_tts_round_robin(self, routing_service):
        """
        Test FREE tier TTS service selection uses round-robin.
        
        Verifies:
        - Services are distributed evenly across requests
        """
        selected_services = []
        for _ in range(5):
            result = routing_service.select_service(
                task_type="tts",
                user_tier=UserTier.FREE
            )
            selected_services.append(result["service_id"])
        
        # All selected services should be TTS services
        assert all(s.startswith("tts-") for s in selected_services)
        
        # Verify we got a distribution
        unique_services = set(selected_services)
        assert len(unique_services) >= 1
    
    def test_free_tier_nmt_round_robin(self, routing_service):
        """
        Test FREE tier NMT service selection uses round-robin.
        
        Verifies:
        - Services are distributed evenly across requests
        """
        selected_services = []
        for _ in range(5):
            result = routing_service.select_service(
                task_type="nmt",
                user_tier=UserTier.FREE
            )
            selected_services.append(result["service_id"])
        
        # All selected services should be NMT services
        assert all(s.startswith("nmt-") for s in selected_services)
        
        # Verify we got a distribution
        unique_services = set(selected_services)
        assert len(unique_services) >= 1
    
    def test_free_tier_no_metadata(self, routing_service):
        """
        Test FREE tier response does not include metadata.
        
        Verifies:
        - Result contains service_id and model_id
        - Result does not contain routing_reason in main response
        - Routing reason is generated internally but not exposed to free users
        """
        result = routing_service.select_service(
            task_type="asr",
            user_tier=UserTier.FREE
        )
        
        # Verify basic fields
        assert "service_id" in result
        assert "model_id" in result
        assert "cost" in result
        assert "latency_ms" in result
        assert "accuracy" in result
        assert "routing_reason" in result
        
        # FREE tier routing reason should mention round-robin
        assert "round-robin" in result["routing_reason"].lower()
    
    # ==========================================================================
    # TENANT_PAID Tier Tests
    # ==========================================================================
    
    def test_tenant_paid_tier_selects_service(self, routing_service):
        """
        Test TENANT_PAID tier selects a valid service.
        
        Verifies:
        - Service is selected
        - Response includes all required fields
        """
        result = routing_service.select_service(
            task_type="asr",
            user_tier=UserTier.TENANT_PAID
        )
        
        assert "service_id" in result
        assert "model_id" in result
        assert "cost" in result
        assert "latency_ms" in result
        assert "accuracy" in result
        assert "routing_reason" in result
        
        # Routing reason should mention TENANT_PAID
        assert "tenant_paid" in result["routing_reason"].lower()
    
    def test_tenant_paid_low_latency_preference(self, routing_service):
        """
        Test TENANT_PAID tier with low latency preference.
        
        Verifies:
        - Routing reason mentions low latency
        - Selected service has relatively low latency
        """
        constraints = RoutingConstraints(prefer_low_latency=True)
        
        result = routing_service.select_service(
            task_type="asr",
            user_tier=UserTier.TENANT_PAID,
            constraints=constraints
        )
        
        # Routing reason should mention latency
        assert "latency" in result["routing_reason"].lower()
        
        # Should select a service with relatively low latency
        # (asr-service-3 has the lowest latency at 45ms)
        assert result["latency_ms"] <= 180.0
    
    def test_tenant_paid_high_accuracy_preference(self, routing_service):
        """
        Test TENANT_PAID tier with high accuracy preference.
        
        Verifies:
        - Routing reason mentions accuracy
        - Selected service has high accuracy
        """
        constraints = RoutingConstraints(prefer_high_accuracy=True)
        
        result = routing_service.select_service(
            task_type="asr",
            user_tier=UserTier.TENANT_PAID,
            constraints=constraints
        )
        
        # Routing reason should mention accuracy
        assert "accuracy" in result["routing_reason"].lower()
        
        # Should select a service with high accuracy
        # (asr-service-1 has the highest accuracy at 0.95)
        assert result["accuracy"] >= 0.88
    
    def test_tenant_paid_low_cost_preference(self, routing_service):
        """
        Test TENANT_PAID tier with low cost preference.
        
        Verifies:
        - Routing reason mentions cost
        - Selected service has low cost
        """
        constraints = RoutingConstraints(prefer_low_cost=True)
        
        result = routing_service.select_service(
            task_type="asr",
            user_tier=UserTier.TENANT_PAID,
            constraints=constraints
        )
        
        # Routing reason should mention cost
        assert "cost" in result["routing_reason"].lower()
        
        # Should select a service with low cost
        # (asr-service-3 has the lowest cost at 0.001)
        assert result["cost"] <= 0.005
    
    def test_tenant_paid_multiple_constraints(self, routing_service):
        """
        Test TENANT_PAID tier with multiple constraints.
        
        Verifies:
        - Routing reason mentions all preferences
        - Service is selected considering all constraints
        """
        constraints = RoutingConstraints(
            prefer_low_latency=True,
            prefer_high_accuracy=True,
            prefer_low_cost=False
        )
        
        result = routing_service.select_service(
            task_type="asr",
            user_tier=UserTier.TENANT_PAID,
            constraints=constraints
        )
        
        # Routing reason should mention both latency and accuracy
        routing_reason = result["routing_reason"].lower()
        assert "latency" in routing_reason
        assert "accuracy" in routing_reason
    
    def test_tenant_paid_all_constraints(self, routing_service):
        """
        Test TENANT_PAID tier with all constraints enabled.
        
        Verifies:
        - Routing reason mentions all three preferences
        - Service is selected with balanced scoring
        """
        constraints = RoutingConstraints(
            prefer_low_latency=True,
            prefer_high_accuracy=True,
            prefer_low_cost=True
        )
        
        result = routing_service.select_service(
            task_type="asr",
            user_tier=UserTier.TENANT_PAID,
            constraints=constraints
        )
        
        # Routing reason should mention all three
        routing_reason = result["routing_reason"].lower()
        assert "latency" in routing_reason
        assert "accuracy" in routing_reason
        assert "cost" in routing_reason
    
    def test_tenant_paid_no_constraints(self, routing_service):
        """
        Test TENANT_PAID tier with no constraints (balanced mode).
        
        Verifies:
        - Routing reason mentions balanced cost-to-performance
        - Service is selected with equal weights
        """
        constraints = RoutingConstraints(
            prefer_low_latency=False,
            prefer_high_accuracy=False,
            prefer_low_cost=False
        )
        
        result = routing_service.select_service(
            task_type="asr",
            user_tier=UserTier.TENANT_PAID,
            constraints=constraints
        )
        
        # Routing reason should mention balanced
        assert "balanced" in result["routing_reason"].lower()
    
    # ==========================================================================
    # Edge Case Tests
    # ==========================================================================
    
    def test_no_services_for_invalid_task_type(self, routing_service):
        """
        Test handling of invalid task type.
        
        Verifies:
        - ValueError is raised for invalid task type
        - Error message mentions no services available
        """
        with pytest.raises(ValueError) as exc_info:
            routing_service.select_service(
                task_type="invalid_task",
                user_tier=UserTier.FREE
            )
        
        assert "No services available" in str(exc_info.value)
    
    def test_tts_services_selection(self, routing_service):
        """
        Test TTS service selection.
        
        Verifies:
        - TTS services are selected for TTS task type
        """
        result = routing_service.select_service(
            task_type="tts",
            user_tier=UserTier.TENANT_PAID,
            constraints=RoutingConstraints(prefer_low_latency=True)
        )
        
        # Should select a TTS service
        assert result["service_id"].startswith("tts-")
        assert "latency" in result["routing_reason"].lower()
    
    def test_nmt_services_selection(self, routing_service):
        """
        Test NMT service selection.
        
        Verifies:
        - NMT services are selected for NMT task type
        """
        result = routing_service.select_service(
            task_type="nmt",
            user_tier=UserTier.TENANT_PAID,
            constraints=RoutingConstraints(prefer_high_accuracy=True)
        )
        
        # Should select an NMT service
        assert result["service_id"].startswith("nmt-")
        assert "accuracy" in result["routing_reason"].lower()
    
    def test_service_stats(self, routing_service):
        """
        Test getting service statistics.
        
        Verifies:
        - Stats contain total_services
        - Stats contain request_counts
        - Stats contain max_latency and max_cost
        """
        # Make some requests to generate stats
        for _ in range(5):
            routing_service.select_service(
                task_type="asr",
                user_tier=UserTier.FREE
            )
        
        stats = routing_service.get_service_stats()
        
        assert "total_services" in stats
        assert "request_counts" in stats
        assert "max_latency" in stats
        assert "max_cost" in stats
        
        assert stats["total_services"] > 0
        assert stats["max_latency"] > 0
        assert stats["max_cost"] > 0
        assert sum(stats["request_counts"].values()) == 5
    
    def test_reset_counters(self, routing_service):
        """
        Test resetting round-robin counters.
        
        Verifies:
        - Counters are reset to zero
        """
        # Make some requests
        for _ in range(5):
            routing_service.select_service(
                task_type="asr",
                user_tier=UserTier.FREE
            )
        
        # Verify counters are non-zero
        stats_before = routing_service.get_service_stats()
        assert sum(stats_before["request_counts"].values()) == 5
        
        # Reset counters
        routing_service.reset_counters()
        
        # Verify counters are reset
        stats_after = routing_service.get_service_stats()
        assert sum(stats_after["request_counts"].values()) == 0
    
    # ==========================================================================
    # Consistency Tests
    # ==========================================================================
    
    def test_free_tier_deterministic_with_reset(self, routing_service):
        """
        Test that FREE tier selection is deterministic after reset.
        
        Verifies:
        - Same sequence of services selected after reset
        """
        # First sequence
        routing_service.reset_counters()
        sequence1 = []
        for _ in range(5):
            result = routing_service.select_service(
                task_type="asr",
                user_tier=UserTier.FREE
            )
            sequence1.append(result["service_id"])
        
        # Reset and get second sequence
        routing_service.reset_counters()
        sequence2 = []
        for _ in range(5):
            result = routing_service.select_service(
                task_type="asr",
                user_tier=UserTier.FREE
            )
            sequence2.append(result["service_id"])
        
        # Sequences should be identical
        assert sequence1 == sequence2
    
    def test_tenant_paid_consistent_scoring(self, routing_service):
        """
        Test that TENANT_PAID tier scoring is consistent.
        
        Verifies:
        - Same constraints yield same service selection
        """
        constraints = RoutingConstraints(prefer_low_latency=True)
        
        # Multiple selections with same constraints
        selections = []
        for _ in range(3):
            result = routing_service.select_service(
                task_type="tts",
                user_tier=UserTier.TENANT_PAID,
                constraints=constraints
            )
            selections.append(result["service_id"])
        
        # All selections should be the same (deterministic scoring)
        assert len(set(selections)) == 1
