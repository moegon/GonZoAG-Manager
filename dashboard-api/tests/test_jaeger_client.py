"""Tests for Jaeger client."""
import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch
import httpx

# Add the dashboard-api directory to Python path
dashboard_api_dir = Path(__file__).parent.parent
sys.path.insert(0, str(dashboard_api_dir))

from clients.jaeger import JaegerClient


@pytest.fixture
def jaeger_client():
    """Create a Jaeger client instance."""
    return JaegerClient(base_url="http://localhost:16686/api")


@pytest.mark.asyncio
async def test_get_services(jaeger_client):
    """Test getting services from Jaeger."""
    mock_response = AsyncMock()
    mock_response.json = lambda: {"data": ["service1", "service2"]}
    mock_response.raise_for_status = lambda: None
    
    with patch.object(jaeger_client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response
        
        services = await jaeger_client.get_services()
        
        assert len(services) == 2
        assert "service1" in services
        assert "service2" in services
        mock_get.assert_called_once_with("http://localhost:16686/api/services")


@pytest.mark.asyncio
async def test_search_traces(jaeger_client):
    """Test searching for traces."""
    mock_response = AsyncMock()
    mock_response.json = lambda: {
        "data": [
            [
                {
                    "traceID": "trace-123",
                    "spans": [{"duration": 1000000, "tags": []}]
                }
            ]
        ]
    }
    mock_response.raise_for_status = lambda: None
    
    with patch.object(jaeger_client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response
        
        result = await jaeger_client.search_traces(
            service="test-service",
            lookback="1h",
            limit=10
        )
        
        assert "data" in result
        assert len(result["data"]) > 0
        mock_get.assert_called_once()


@pytest.mark.asyncio
async def test_get_trace(jaeger_client):
    """Test getting a trace by ID."""
    mock_response = AsyncMock()
    mock_response.json = lambda: {
        "data": [{
            "traceID": "trace-123",
            "spans": []
        }]
    }
    mock_response.raise_for_status = lambda: None
    
    with patch.object(jaeger_client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response
        
        result = await jaeger_client.get_trace("trace-123")
        
        assert "data" in result
        mock_get.assert_called_once_with("http://localhost:16686/api/traces/trace-123")


@pytest.mark.asyncio
async def test_close(jaeger_client):
    """Test closing the client."""
    with patch.object(jaeger_client.client, "aclose") as mock_close:
        await jaeger_client.close()
        mock_close.assert_called_once()

