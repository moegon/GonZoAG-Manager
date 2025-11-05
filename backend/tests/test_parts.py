"""Tests for parts endpoints."""
import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch
from fastapi import status

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))


@patch("routers.parts.httpx.AsyncClient")
def test_get_parts_external_api(mock_client_class, test_client):
    """Test getting parts from external API."""
    # Mock the external API response
    mock_response = AsyncMock()
    mock_response.json = lambda: [{"partNumber": "EXT-123", "name": "External Part"}]
    mock_response.raise_for_status = lambda: None
    
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(return_value=mock_response)
    
    mock_context = AsyncMock()
    mock_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_context.__aexit__ = AsyncMock(return_value=None)
    mock_client_class.return_value = mock_context
    
    response = test_client.post(
        "/api/v1/integration/parts",
        json={"partNumbers": ["EXT-123", "EXT-456"]}
    )
    assert response.status_code == status.HTTP_200_OK
    results = response.json()
    assert isinstance(results, list)
    assert len(results) > 0


@patch("routers.parts.httpx.AsyncClient")
def test_get_parts_empty_list(mock_client_class, test_client):
    """Test getting parts with empty part numbers list."""
    # Mock for empty list case
    mock_response = AsyncMock()
    mock_response.json = lambda: []
    mock_response.raise_for_status = lambda: None
    
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(return_value=mock_response)
    
    mock_context = AsyncMock()
    mock_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_context.__aexit__ = AsyncMock(return_value=None)
    mock_client_class.return_value = mock_context
    
    response = test_client.post(
        "/api/v1/integration/parts",
        json={"partNumbers": []}
    )
    # Should handle empty list gracefully
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST]


@patch("routers.parts.httpx.AsyncClient")
def test_get_parts_api_error(mock_client_class, test_client):
    """Test handling external API errors."""
    import httpx
    
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(side_effect=httpx.HTTPError("Connection error"))
    
    mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)
    
    response = test_client.post(
        "/api/v1/integration/parts",
        json={"partNumbers": ["PART-123"]}
    )
    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert "External API error" in response.json()["detail"]

