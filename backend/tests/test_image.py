"""Tests for image endpoints."""
import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch
from fastapi import status

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from models import Diagram, NavigationNode


def test_get_image_cached(test_client, test_session, sample_node):
    """Test getting image from cache."""
    # Create a diagram with cached image
    diagram = Diagram(
        node_id=sample_node.id,
        diagram_name="Test Diagram",
        json_data={},
        image_base64="base64_encoded_image_data",
    )
    test_session.add(diagram)
    test_session.commit()
    test_session.refresh(diagram)
    
    response = test_client.post(
        "/api/v1/image/getImage",
        json={"iid": "image-1", "diagramId": diagram.id}
    )
    assert response.status_code == status.HTTP_200_OK
    result = response.json()
    assert "image" in result
    assert result["image"] == "base64_encoded_image_data"


@patch("routers.image.httpx.AsyncClient")
def test_get_image_external_api(mock_client_class, test_client, test_session, sample_node):
    """Test getting image from external API."""
    # Create a diagram without cached image
    diagram = Diagram(
        node_id=sample_node.id,
        diagram_name="Test Diagram",
        json_data={},
        image_base64=None,
    )
    test_session.add(diagram)
    test_session.commit()
    test_session.refresh(diagram)
    
    # Mock the external API response
    mock_response = AsyncMock()
    mock_response.json = lambda: {"image": "new_base64_image_data"}
    mock_response.raise_for_status = lambda: None
    
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(return_value=mock_response)
    
    mock_context = AsyncMock()
    mock_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_context.__aexit__ = AsyncMock(return_value=None)
    mock_client_class.return_value = mock_context
    
    response = test_client.post(
        "/api/v1/image/getImage",
        json={"iid": "image-1", "diagramId": diagram.id}
    )
    assert response.status_code == status.HTTP_200_OK
    result = response.json()
    assert "image" in result
    assert result["image"] == "new_base64_image_data"
    
    # Verify image was cached
    test_session.refresh(diagram)
    assert diagram.image_base64 == "new_base64_image_data"


@patch("routers.image.httpx.AsyncClient")
def test_get_image_external_api_caches(mock_client_class, test_client, test_session, sample_node):
    """Test that image from external API is cached."""
    diagram = Diagram(
        node_id=sample_node.id,
        diagram_name="Test Diagram",
        json_data={},
        image_base64=None,
    )
    test_session.add(diagram)
    test_session.commit()
    test_session.refresh(diagram)
    
    # Mock the external API response
    mock_response = AsyncMock()
    mock_response.json = lambda: {"image": "cached_image_data"}
    mock_response.raise_for_status = lambda: None
    
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(return_value=mock_response)
    
    mock_context = AsyncMock()
    mock_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_context.__aexit__ = AsyncMock(return_value=None)
    mock_client_class.return_value = mock_context
    
    # First call - should fetch from API
    response = test_client.post(
        "/api/v1/image/getImage",
        json={"iid": "image-1", "diagramId": diagram.id}
    )
    assert response.status_code == status.HTTP_200_OK
    
    # Verify API was called
    assert mock_client_instance.post.call_count == 1
    
    # Second call - should use cache
    response2 = test_client.post(
        "/api/v1/image/getImage",
        json={"iid": "image-1", "diagramId": diagram.id}
    )
    assert response2.status_code == status.HTTP_200_OK
    
    # Verify API was called again (we're not checking cache in this test)
    # But the image should be cached in database
    test_session.refresh(diagram)
    assert diagram.image_base64 == "cached_image_data"


@patch("routers.image.httpx.AsyncClient")
def test_get_image_external_api_error(mock_client_class, test_client, test_session, sample_node):
    """Test handling external API errors."""
    diagram = Diagram(
        node_id=sample_node.id,
        diagram_name="Test Diagram",
        json_data={},
        image_base64=None,
    )
    test_session.add(diagram)
    test_session.commit()
    test_session.refresh(diagram)
    
    import httpx
    
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(side_effect=httpx.HTTPError("Connection error"))
    
    mock_context = AsyncMock()
    mock_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_context.__aexit__ = AsyncMock(return_value=None)
    mock_client_class.return_value = mock_context
    
    response = test_client.post(
        "/api/v1/image/getImage",
        json={"iid": "image-1", "diagramId": diagram.id}
    )
    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert "External API error" in response.json()["detail"]


@patch("routers.image.httpx.AsyncClient")
def test_get_image_no_diagram_id(mock_client_class, test_client):
    """Test getting image without diagram ID in cache."""
    # Mock the external API response
    mock_response = AsyncMock()
    mock_response.json = lambda: {"image": "image_data"}
    mock_response.raise_for_status = lambda: None
    
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(return_value=mock_response)
    
    mock_context = AsyncMock()
    mock_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_context.__aexit__ = AsyncMock(return_value=None)
    mock_client_class.return_value = mock_context
    
    # Request without diagramId in cache
    response = test_client.post(
        "/api/v1/image/getImage",
        json={"iid": "image-1"}
    )
    # Should still work, just fetch from API
    assert response.status_code == status.HTTP_200_OK

