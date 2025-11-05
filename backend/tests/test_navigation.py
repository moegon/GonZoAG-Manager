"""Tests for navigation endpoints."""
import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch
from fastapi import status

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))


def test_get_children_cached(test_client, sample_model, sample_node):
    """Test getting children from cache."""
    response = test_client.post(
        "/api/v1/navigation/p/getChildren",
        json={"modelId": sample_model.id, "parentId": None}
    )
    assert response.status_code == status.HTTP_200_OK
    results = response.json()
    assert len(results) > 0
    assert results[0]["id"] == "node-1"


def test_get_children_with_parent(test_client, test_session, sample_model, sample_node):
    """Test getting children with parent ID."""
    # Create a child node
    from models import NavigationNode
    
    child_node = NavigationNode(
        model_id=sample_model.id,
        node_id="child-1",
        node_title="Child Node",  # Use node_title not node_name
        parent_id=sample_node.id,
        json_data={"id": "child-1", "title": "Child Node"},
    )
    test_session.add(child_node)
    test_session.commit()
    test_session.refresh(child_node)
    
    response = test_client.post(
        "/api/v1/navigation/p/getChildren",
        json={"modelId": sample_model.id, "parentId": sample_node.id}
    )
    assert response.status_code == status.HTTP_200_OK
    results = response.json()
    assert len(results) > 0


@patch("routers.navigation.httpx.AsyncClient")
def test_get_children_external_api(mock_client_class, test_client, sample_model):
    """Test getting children from external API."""
    # Mock the external API response
    mock_response = AsyncMock()
    mock_response.json = lambda: [{"id": "external-node", "title": "External Node"}]
    mock_response.raise_for_status = lambda: None
    
    mock_client_instance = AsyncMock()
    mock_client_instance.post = AsyncMock(return_value=mock_response)
    
    mock_context = AsyncMock()
    mock_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_context.__aexit__ = AsyncMock(return_value=None)
    mock_client_class.return_value = mock_context
    
    response = test_client.post(
        "/api/v1/navigation/p/getChildren",
        json={"modelId": sample_model.id, "parentId": None}
    )
    assert response.status_code == status.HTTP_200_OK
    results = response.json()
    assert len(results) > 0

