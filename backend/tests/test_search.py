"""Tests for search endpoints."""
import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch
from fastapi import status

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))


def test_search_model_cached(test_client, sample_model):
    """Test searching for models from cache."""
    response = test_client.get("/api/v1/search/model?q=Test")
    assert response.status_code == status.HTTP_200_OK
    results = response.json()
    assert len(results) > 0
    assert results[0]["name"] == "Test Model"


@patch("routers.search.httpx.AsyncClient")
def test_search_model_no_results(mock_client_class, test_client):
    """Test searching for models with no results."""
    # Mock empty response from external API
    mock_response = AsyncMock()
    mock_response.json = lambda: []
    mock_response.raise_for_status = lambda: None
    
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(return_value=mock_response)
    
    mock_context = AsyncMock()
    mock_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_context.__aexit__ = AsyncMock(return_value=None)
    mock_client_class.return_value = mock_context
    
    response = test_client.get("/api/v1/search/model?q=NonexistentModel")
    assert response.status_code == status.HTTP_200_OK
    results = response.json()
    # Should return empty list or API results
    assert isinstance(results, list)


@patch("routers.search.httpx.AsyncClient")
def test_search_model_external_api(mock_client_class, test_client):
    """Test searching for models from external API."""
    # Mock the external API response
    mock_response = AsyncMock()
    mock_response.json = lambda: [{"name": "External Model", "id": "ext-123"}]
    mock_response.raise_for_status = lambda: None
    
    # Create a proper async context manager mock
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(return_value=mock_response)
    
    mock_context = AsyncMock()
    mock_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_context.__aexit__ = AsyncMock(return_value=None)
    mock_client_class.return_value = mock_context
    
    response = test_client.get("/api/v1/search/model?q=External")
    assert response.status_code == status.HTTP_200_OK
    results = response.json()
    assert len(results) > 0
    assert results[0]["name"] == "External Model"


@patch("routers.search.httpx.AsyncClient")
def test_search_model_external_api_error(mock_client_class, test_client):
    """Test handling external API errors."""
    import httpx
    
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(side_effect=httpx.HTTPError("Connection error"))
    
    mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)
    
    response = test_client.get("/api/v1/search/model?q=Error")
    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert "External API error" in response.json()["detail"]

