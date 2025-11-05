"""Pytest configuration and fixtures for dashboard-api."""
import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from typing import Optional

# Add the dashboard-api directory to Python path
dashboard_api_dir = Path(__file__).parent.parent
sys.path.insert(0, str(dashboard_api_dir))

from main import app
from routers.observability import auth_required


@pytest.fixture(scope="function")
def test_client():
    """Get test FastAPI client."""
    # Mock auth_required to bypass authentication in tests
    def mock_auth_required():
        def _mock() -> Optional[dict]:
            return None  # No auth for tests
        return _mock
    
    app.dependency_overrides[auth_required] = mock_auth_required
    
    client = TestClient(app)
    yield client
    
    # Clean up
    app.dependency_overrides.clear()


@pytest.fixture
def mock_jaeger_client():
    """Mock Jaeger client."""
    with patch("routers.observability.jaeger_client") as mock:
        yield mock

