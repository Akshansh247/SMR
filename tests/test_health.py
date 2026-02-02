"""
Tests for health check endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestHealthEndpoints:
    """Tests for health check endpoints."""
    
    def test_liveness_check(self, test_client):
        """Test liveness endpoint returns alive status."""
        response = test_client.get("/live")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "alive"
    
    def test_root_endpoint(self, test_client):
        """Test root endpoint returns service info."""
        response = test_client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "smart-router-service"
        assert "version" in data

