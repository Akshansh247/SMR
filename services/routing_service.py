"""
Simplified routing service for intelligent service selection.

This module provides a simplified routing service that uses mock service data
for routing decisions. It supports two user tiers:

- FREE: Simple round-robin selection from available services
- TENANT_PAID: Weighted scoring based on routing constraints (latency, accuracy, cost)

Usage:
    from services.routing_service import SimplifiedRoutingService
    from models.request_models import RoutingConstraints, UserTier

    router = SimplifiedRoutingService()
    result = router.select_service(
        task_type="asr",
        user_tier=UserTier.TENANT_PAID,
        constraints=RoutingConstraints(prefer_low_latency=True)
    )
"""

import logging
from typing import Optional, List, Dict, Any
from collections import defaultdict

from models.mock_services import MockService, get_services_by_task_type, get_all_services
from models.request_models import RoutingConstraints, UserTier

logger = logging.getLogger(__name__)


class SimplifiedRoutingService:
    """Simplified routing service for selecting optimal AI inference services.

    This service provides intelligent routing based on user tier:
    - FREE users: Simple round-robin selection for basic load distribution
    - TENANT_PAID users: Weighted scoring based on latency, accuracy, and cost preferences

    Attributes:
        _services: List of all available mock services
        _round_robin_counters: Tracks request counts per service_id for round-robin
        _max_latency: Maximum latency across all services (for normalization)
        _max_cost: Maximum cost across all services (for normalization)
    """

    def __init__(self) -> None:
        """Initialize the routing service with mock service data."""
        self._services: List[MockService] = get_all_services()
        self._round_robin_counters: Dict[str, int] = defaultdict(int)

        # Pre-calculate max values for normalization
        if self._services:
            self._max_latency: float = max(s.avg_latency_ms for s in self._services)
            self._max_cost: float = max(s.cost_per_request for s in self._services)
        else:
            self._max_latency = 1.0
            self._max_cost = 1.0

        logger.info(
            f"Initialized SimplifiedRoutingService with {len(self._services)} services"
        )

    def select_service(
        self,
        task_type: str,
        user_tier: UserTier,
        constraints: Optional[RoutingConstraints] = None
    ) -> Dict[str, Any]:
        """Select the optimal service for a given task and user tier.

        This is the main routing method that determines which service to use
        based on the user's tier and optional routing constraints.

        Args:
            task_type: The type of AI task ("asr", "tts", "nmt", etc.)
            user_tier: The user's tier level (FREE or TENANT_PAID)
            constraints: Optional routing constraints for service selection.
                        Only used for TENANT_PAID tier.

        Returns:
            Dictionary containing:
                - service_id: Selected service identifier
                - model_id: Model identifier for the selected service
                - cost: Cost per request for the selected service
                - latency_ms: Average latency of the selected service
                - accuracy: Accuracy score of the selected service
                - routing_reason: Human-readable explanation of the selection

        Raises:
            ValueError: If no services are available for the task type
        """
        # Get services for the task type
        services = self._get_services_for_task(task_type)

        if not services:
            raise ValueError(f"No services available for task type: {task_type}")

        # Route based on user tier
        if user_tier == UserTier.FREE:
            selected_service = self._select_round_robin(services)
        else:  # TENANT_PAID
            selected_service = self._select_weighted(services, constraints)

        # Generate routing reason
        routing_reason = self._generate_routing_reason(
            selected_service, user_tier, constraints
        )

        logger.info(
            f"Selected service {selected_service.service_id} for {task_type} "
            f"(tier: {user_tier.value})"
        )

        return {
            "service_id": selected_service.service_id,
            "model_id": selected_service.model_id,
            "cost": selected_service.cost_per_request,
            "latency_ms": selected_service.avg_latency_ms,
            "accuracy": selected_service.accuracy_score,
            "routing_reason": routing_reason
        }

    def _get_services_for_task(self, task_type: str) -> List[MockService]:
        """Filter services by task type.

        Args:
            task_type: The task type to filter by ("asr", "tts", "nmt", etc.)

        Returns:
            List of mock services matching the task type
        """
        return get_services_by_task_type(task_type)

    def _select_round_robin(self, services: List[MockService]) -> MockService:
        """Select a service using round-robin algorithm.

        Simple round-robin selection based on request counts per service.
        The service with the lowest request count is selected.

        Args:
            services: List of available services

        Returns:
            Selected service
        """
        # Find the service with the minimum request count
        selected_service = min(
            services,
            key=lambda s: self._round_robin_counters[s.service_id]
        )

        # Increment the counter for the selected service
        self._round_robin_counters[selected_service.service_id] += 1

        return selected_service

    def _select_weighted(
        self,
        services: List[MockService],
        constraints: Optional[RoutingConstraints]
    ) -> MockService:
        """Select a service using weighted scoring algorithm.

        Scores each service based on normalized latency, accuracy, and cost,
        with weights determined by the routing constraints.

        Args:
            services: List of available services
            constraints: Routing constraints determining scoring weights

        Returns:
            Service with the highest weighted score
        """
        # Default constraints if none provided
        if constraints is None:
            constraints = RoutingConstraints()

        # Calculate scores for all services
        scored_services = [
            (service, self._calculate_service_score(service, constraints))
            for service in services
        ]

        # Select the service with the highest score
        selected_service, best_score = max(
            scored_services,
            key=lambda x: x[1]
        )

        logger.debug(
            f"Weighted selection: {selected_service.service_id} "
            f"with score {best_score:.4f}"
        )

        return selected_service

    def _calculate_service_score(
        self,
        service: MockService,
        constraints: RoutingConstraints
    ) -> float:
        """Calculate weighted score for a service.

        Normalizes latency, accuracy, and cost to 0-1 scale and applies
        weights based on routing constraints. Higher score = better service.

        Scoring logic:
        - Latency: Lower is better, normalized as 1 - (latency / max_latency)
        - Accuracy: Already 0-1, higher is better
        - Cost: Lower is better, normalized as 1 - (cost / max_cost)

        Weights:
        - 0.33 for each constraint that is True
        - 0.1 for each constraint that is False
        - Weights are normalized to sum to 1

        Args:
            service: The service to score
            constraints: Routing constraints determining weights

        Returns:
            Weighted score (0.0 to 1.0, higher is better)
        """
        # Normalize metrics to 0-1 scale (1 is best)
        latency_score = 1 - (service.avg_latency_ms / self._max_latency)
        accuracy_score = service.accuracy_score  # Already 0-1
        cost_score = 1 - (service.cost_per_request / self._max_cost)

        # Apply weights based on constraints
        weights = {
            'latency': 0.33 if constraints.prefer_low_latency else 0.1,
            'accuracy': 0.33 if constraints.prefer_high_accuracy else 0.1,
            'cost': 0.33 if constraints.prefer_low_cost else 0.1
        }

        # Normalize weights to sum to 1
        total_weight = sum(weights.values())
        weights = {k: v / total_weight for k, v in weights.items()}

        # Calculate weighted score
        score = (
            weights['latency'] * latency_score +
            weights['accuracy'] * accuracy_score +
            weights['cost'] * cost_score
        )

        return score

    def _generate_routing_reason(
        self,
        selected_service: MockService,
        user_tier: UserTier,
        constraints: Optional[RoutingConstraints]
    ) -> str:
        """Generate a human-readable explanation for the routing decision.

        Args:
            selected_service: The service that was selected
            user_tier: The user's tier level
            constraints: Routing constraints used (if any)

        Returns:
            Human-readable string explaining the selection
        """
        if user_tier == UserTier.FREE:
            request_count = self._round_robin_counters[selected_service.service_id]
            return (
                f"Selected via round-robin for FREE tier load balancing. "
                f"Service '{selected_service.service_id}' has handled "
                f"{request_count} requests. "
                f"Model: {selected_service.model_id}"
            )

        # TENANT_PAID tier - explain based on constraints
        prefs = []
        if constraints:
            if constraints.prefer_low_latency:
                prefs.append("low latency")
            if constraints.prefer_high_accuracy:
                prefs.append("high accuracy")
            if constraints.prefer_low_cost:
                prefs.append("low cost")

        if prefs:
            pref_str = ", ".join(prefs)
            return (
                f"Selected '{selected_service.service_id}' for TENANT_PAID tier "
                f"optimizing for {pref_str}. "
                f"Model: {selected_service.model_id}, "
                f"Latency: {selected_service.avg_latency_ms:.0f}ms, "
                f"Accuracy: {selected_service.accuracy_score:.2f}, "
                f"Cost: ${selected_service.cost_per_request:.4f}"
            )
        else:
            return (
                f"Selected '{selected_service.service_id}' for TENANT_PAID tier "
                f"with balanced cost-to-performance ratio. "
                f"Model: {selected_service.model_id}, "
                f"Latency: {selected_service.avg_latency_ms:.0f}ms, "
                f"Accuracy: {selected_service.accuracy_score:.2f}, "
                f"Cost: ${selected_service.cost_per_request:.4f}"
            )

    def get_service_stats(self) -> Dict[str, Any]:
        """Get statistics about service usage.

        Returns:
            Dictionary containing service usage statistics
        """
        return {
            "total_services": len(self._services),
            "request_counts": dict(self._round_robin_counters),
            "max_latency": self._max_latency,
            "max_cost": self._max_cost
        }

    def reset_counters(self) -> None:
        """Reset round-robin counters. Useful for testing."""
        self._round_robin_counters.clear()
        logger.info("Reset round-robin counters")
