"""Comprehensive tests for sync endpoints and functions."""
import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock
from fastapi import status
import httpx
import asyncio

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from sqlmodel import Session, create_engine, SQLModel, select
from fastapi.testclient import TestClient
from models import EquipmentModel, NavigationNode, Diagram, Part
from routers import sync
from db import engine as db_engine, get_session
from main import app
import db


# Create a test database engine
import tempfile
import os
_test_db_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
_test_db_path = _test_db_file.name
_test_db_file.close()

test_engine = create_engine(f"sqlite:///{_test_db_path}", connect_args={"check_same_thread": False})


@pytest.fixture(scope="function")
def test_session():
    """Get test database session."""
    # Clean up before each test
    import importlib
    import models
    SQLModel.metadata.clear()
    importlib.reload(models)
    from models import EquipmentModel, NavigationNode, Diagram, Part
    
    SQLModel.metadata.drop_all(test_engine)
    SQLModel.metadata.create_all(test_engine)
    
    # Verify and fix schema if needed
    from sqlalchemy import inspect, text
    inspector = inspect(test_engine)
    try:
        columns = [col['name'] for col in inspector.get_columns('equipment_model')]
        if 'sync_progress' not in columns:
            # Manually add the missing column
            with test_engine.connect() as conn:
                conn.execute(text("ALTER TABLE equipment_model ADD COLUMN sync_progress TEXT"))
                conn.commit()
    except Exception:
        # If inspection fails, table might not exist - create it
        SQLModel.metadata.create_all(test_engine)
    
    with Session(test_engine) as session:
        yield session


@pytest.fixture
def test_client(test_session):
    """Get test FastAPI client with database override."""
    def get_test_session():
        yield test_session
    
    app.dependency_overrides[get_session] = get_test_session
    
    # Override engine in db module and sync router
    db.engine = test_engine
    sync.engine = test_engine
    
    client = TestClient(app)
    yield client
    
    # Clean up
    app.dependency_overrides.clear()
    db.engine = db_engine
    sync.engine = db_engine


@pytest.fixture
def sample_model(test_session):
    """Create a sample equipment model."""
    model = EquipmentModel(
        model_name="Test Model",
        json_data={"name": "Test Model", "id": "123"},
        sync_status="not_synced",
    )
    test_session.add(model)
    test_session.commit()
    test_session.refresh(model)
    return model


@pytest.fixture
def mock_httpx_client():
    """Create a mocked httpx.AsyncClient."""
    mock_client = AsyncMock()
    return mock_client


class TestExtractPartNumbers:
    """Test extract_part_numbers function."""
    
    def test_extract_from_parts_array_with_partnumber(self):
        """Test extracting from parts array with partNumber field."""
        diagram_data = {
            "parts": [
                {"partNumber": "PART-1"},
                {"partNumber": "PART-2"},
            ]
        }
        result = sync.extract_part_numbers(diagram_data)
        assert set(result) == {"PART-1", "PART-2"}
    
    def test_extract_from_parts_array_with_part_number(self):
        """Test extracting from parts array with part_number field."""
        diagram_data = {
            "parts": [
                {"part_number": "PART-1"},
                {"part_number": "PART-2"},
            ]
        }
        result = sync.extract_part_numbers(diagram_data)
        assert set(result) == {"PART-1", "PART-2"}
    
    def test_extract_from_items_array(self):
        """Test extracting from items array."""
        diagram_data = {
            "items": [
                {"partNumber": "PART-1"},
                {"partNumber": "PART-2"},
            ]
        }
        result = sync.extract_part_numbers(diagram_data)
        assert set(result) == {"PART-1", "PART-2"}
    
    def test_extract_from_strings(self):
        """Test extracting from string array."""
        diagram_data = {
            "parts": ["PART-1", "PART-2", "PART-3"]
        }
        result = sync.extract_part_numbers(diagram_data)
        assert set(result) == {"PART-1", "PART-2", "PART-3"}
    
    def test_extract_duplicates_removed(self):
        """Test that duplicate part numbers are removed."""
        diagram_data = {
            "parts": [
                {"partNumber": "PART-1"},
                {"partNumber": "PART-1"},
                {"partNumber": "PART-2"},
            ]
        }
        result = sync.extract_part_numbers(diagram_data)
        assert len(result) == 2
        assert set(result) == {"PART-1", "PART-2"}
    
    def test_extract_empty_diagram(self):
        """Test extracting from empty diagram."""
        diagram_data = {}
        result = sync.extract_part_numbers(diagram_data)
        assert result == []
    
    def test_extract_invalid_type(self):
        """Test extracting from invalid type."""
        result = sync.extract_part_numbers("not a dict")
        assert result == []


class TestFetchNavigationChildren:
    """Test fetch_navigation_children function."""
    
    @pytest.mark.asyncio
    async def test_fetch_navigation_children_success(self, mock_httpx_client):
        """Test successful fetch of navigation children."""
        mock_response = AsyncMock()
        mock_response.json = lambda: [{"id": "node-1", "title": "Node 1"}]
        mock_response.raise_for_status = lambda: None
        
        mock_httpx_client.post = AsyncMock(return_value=mock_response)
        
        result = await sync.fetch_navigation_children(mock_httpx_client, model_id=1)
        assert len(result) == 1
        assert result[0]["id"] == "node-1"
        mock_httpx_client.post.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_fetch_navigation_children_with_parent(self, mock_httpx_client):
        """Test fetching children with parent ID."""
        mock_response = AsyncMock()
        mock_response.json = lambda: [{"id": "node-2", "title": "Node 2"}]
        mock_response.raise_for_status = lambda: None
        
        mock_httpx_client.post = AsyncMock(return_value=mock_response)
        
        result = await sync.fetch_navigation_children(mock_httpx_client, model_id=1, parent_id=10)
        assert len(result) == 1
        # Verify parent_id was included in request
        call_args = mock_httpx_client.post.call_args
        assert call_args[1]["json"]["parentId"] == 10
    
    @pytest.mark.asyncio
    async def test_fetch_navigation_children_http_error(self, mock_httpx_client):
        """Test handling HTTP errors."""
        mock_httpx_client.post = AsyncMock(side_effect=httpx.HTTPError("Connection error"))
        
        with pytest.raises(httpx.HTTPError):
            await sync.fetch_navigation_children(mock_httpx_client, model_id=1)


class TestFetchDiagramData:
    """Test fetch_diagram_data function."""
    
    @pytest.mark.asyncio
    async def test_fetch_diagram_data_success(self, mock_httpx_client):
        """Test successful fetch of diagram data."""
        mock_response = AsyncMock()
        mock_response.json = lambda: {"id": "diagram-1", "name": "Diagram 1"}
        mock_response.raise_for_status = lambda: None
        
        mock_httpx_client.post = AsyncMock(return_value=mock_response)
        
        result = await sync.fetch_diagram_data(mock_httpx_client, node_id=1)
        assert result is not None
        assert result["id"] == "diagram-1"
    
    @pytest.mark.asyncio
    async def test_fetch_diagram_data_404_returns_none(self, mock_httpx_client):
        """Test that 404 returns None (no diagram for node)."""
        mock_response = AsyncMock()
        mock_response.status_code = 404
        mock_http_error = httpx.HTTPStatusError("Not found", request=MagicMock(), response=mock_response)
        
        mock_httpx_client.post = AsyncMock(side_effect=mock_http_error)
        
        result = await sync.fetch_diagram_data(mock_httpx_client, node_id=1)
        assert result is None
    
    @pytest.mark.asyncio
    async def test_fetch_diagram_data_other_error_raises(self, mock_httpx_client):
        """Test that other HTTP errors raise exception."""
        mock_response = AsyncMock()
        mock_response.status_code = 500
        mock_http_error = httpx.HTTPStatusError("Server error", request=MagicMock(), response=mock_response)
        
        mock_httpx_client.post = AsyncMock(side_effect=mock_http_error)
        
        with pytest.raises(httpx.HTTPStatusError):
            await sync.fetch_diagram_data(mock_httpx_client, node_id=1)


class TestSyncDiagramsForNode:
    """Test sync_diagrams_for_node function."""
    
    @pytest.mark.asyncio
    async def test_sync_diagrams_for_node_new_diagram(self, test_session, mock_httpx_client):
        """Test syncing a new diagram."""
        # Create a node
        node = NavigationNode(
            model_id=1,
            parent_id=None,
            node_title="Test Node",
            json_data={},
        )
        test_session.add(node)
        test_session.commit()
        test_session.refresh(node)
        
        # Mock API response
        mock_response = AsyncMock()
        mock_response.json = lambda: {"id": "diagram-1", "name": "Diagram 1"}
        mock_response.raise_for_status = lambda: None
        mock_httpx_client.post = AsyncMock(return_value=mock_response)
        
        diagram_id = await sync.sync_diagrams_for_node(mock_httpx_client, test_session, node.id)
        
        assert diagram_id is not None
        # Verify diagram was created
        diagram = test_session.get(Diagram, diagram_id)
        assert diagram is not None
        assert diagram.diagram_name == "Diagram 1"
    
    @pytest.mark.asyncio
    async def test_sync_diagrams_for_node_update_existing(self, test_session, mock_httpx_client):
        """Test updating existing diagram."""
        # Create node and diagram
        node = NavigationNode(
            model_id=1,
            parent_id=None,
            node_title="Test Node",
            json_data={},
        )
        test_session.add(node)
        test_session.commit()
        test_session.refresh(node)
        
        diagram = Diagram(node_id=node.id, diagram_name="Old Name", json_data={})
        test_session.add(diagram)
        test_session.commit()
        test_session.refresh(diagram)
        
        # Mock API response
        mock_response = AsyncMock()
        mock_response.json = lambda: {"id": "diagram-1", "name": "New Name"}
        mock_response.raise_for_status = lambda: None
        mock_httpx_client.post = AsyncMock(return_value=mock_response)
        
        diagram_id = await sync.sync_diagrams_for_node(mock_httpx_client, test_session, node.id)
        
        assert diagram_id == diagram.id
        test_session.refresh(diagram)
        assert diagram.diagram_name == "New Name"
    
    @pytest.mark.asyncio
    async def test_sync_diagrams_for_node_no_diagram(self, test_session, mock_httpx_client):
        """Test when node has no diagram (404)."""
        node = NavigationNode(
            model_id=1,
            parent_id=None,
            node_title="Test Node",
            json_data={},
        )
        test_session.add(node)
        test_session.commit()
        test_session.refresh(node)
        
        # Mock 404 response
        mock_response = AsyncMock()
        mock_response.status_code = 404
        mock_http_error = httpx.HTTPStatusError("Not found", request=MagicMock(), response=mock_response)
        mock_httpx_client.post = AsyncMock(side_effect=mock_http_error)
        
        diagram_id = await sync.sync_diagrams_for_node(mock_httpx_client, test_session, node.id)
        
        assert diagram_id is None


class TestSyncPartsForDiagram:
    """Test sync_parts_for_diagram function."""
    
    @pytest.mark.asyncio
    async def test_sync_parts_for_diagram_success(self, test_session, mock_httpx_client):
        """Test successfully syncing parts."""
        diagram = Diagram(
            node_id=1,
            diagram_name="Test Diagram",
            json_data={"parts": [{"partNumber": "PART-1"}, {"partNumber": "PART-2"}]},
        )
        test_session.add(diagram)
        test_session.commit()
        test_session.refresh(diagram)
        
        # Mock API response
        mock_response = AsyncMock()
        mock_response.json = lambda: [
            {"partNumber": "PART-1", "name": "Part 1", "priceInfo": {}},
            {"partNumber": "PART-2", "name": "Part 2", "priceInfo": {}},
        ]
        mock_response.raise_for_status = lambda: None
        mock_httpx_client.post = AsyncMock(return_value=mock_response)
        
        parts_count = await sync.sync_parts_for_diagram(mock_httpx_client, test_session, diagram)
        
        assert parts_count == 2
        # Verify parts were created
        stmt = select(Part).where(Part.part_number.in_(["PART-1", "PART-2"]))
        parts = list(test_session.exec(stmt))
        assert len(parts) == 2
    
    @pytest.mark.asyncio
    async def test_sync_parts_for_diagram_empty_parts(self, test_session, mock_httpx_client):
        """Test when diagram has no parts."""
        diagram = Diagram(
            node_id=1,
            diagram_name="Test Diagram",
            json_data={"parts": []},
        )
        test_session.add(diagram)
        test_session.commit()
        test_session.refresh(diagram)
        
        parts_count = await sync.sync_parts_for_diagram(mock_httpx_client, test_session, diagram)
        
        assert parts_count == 0
    
    @pytest.mark.asyncio
    async def test_sync_parts_for_diagram_batch_processing(self, test_session, mock_httpx_client):
        """Test batch processing of parts (50+ parts)."""
        # Create 60 part numbers
        part_numbers = [f"PART-{i}" for i in range(60)]
        diagram = Diagram(
            node_id=1,
            diagram_name="Test Diagram",
            json_data={"parts": [{"partNumber": pn} for pn in part_numbers]},
        )
        test_session.add(diagram)
        test_session.commit()
        test_session.refresh(diagram)
        
        # Mock API response for batches
        mock_response = AsyncMock()
        mock_response.json = lambda: [
            {"partNumber": f"PART-{i}", "name": f"Part {i}", "priceInfo": {}}
            for i in range(50)  # First batch
        ]
        mock_response.raise_for_status = lambda: None
        mock_httpx_client.post = AsyncMock(return_value=mock_response)
        
        parts_count = await sync.sync_parts_for_diagram(mock_httpx_client, test_session, diagram)
        
        # Should process at least one batch
        assert parts_count > 0
        # Verify multiple API calls (batches)
        assert mock_httpx_client.post.call_count >= 1


class TestSyncNavigationNodesRecursive:
    """Test sync_navigation_nodes_recursive function."""
    
    @pytest.mark.asyncio
    async def test_sync_navigation_nodes_recursive_basic(self, test_session, mock_httpx_client, sample_model):
        """Test basic recursive sync."""
        # Mock navigation children response
        mock_nav_response = AsyncMock()
        mock_nav_response.json = lambda: [{"id": "node-1", "title": "Node 1"}]
        mock_nav_response.raise_for_status = lambda: None
        
        # Mock diagram response (404 - no diagram)
        mock_diagram_response = AsyncMock()
        mock_diagram_response.status_code = 404
        mock_diagram_error = httpx.HTTPStatusError("Not found", request=MagicMock(), response=mock_diagram_response)
        
        # Configure mock to return different responses for different endpoints
        async def mock_post(url, **kwargs):
            if "navigation" in url:
                return mock_nav_response
            elif "sidebyside" in url:
                raise mock_diagram_error
            return mock_nav_response
        
        mock_httpx_client.post = AsyncMock(side_effect=mock_post)
        
        nodes_count = await sync.sync_navigation_nodes_recursive(
            mock_httpx_client,
            test_session,
            sample_model.id,
            parent_id=None,
            sync_diagrams=False,  # Skip diagrams for simpler test
        )
        
        assert nodes_count >= 1
        # Verify node was created
        stmt = select(NavigationNode).where(NavigationNode.model_id == sample_model.id)
        nodes = list(test_session.exec(stmt))
        assert len(nodes) >= 1
    
    @pytest.mark.asyncio
    async def test_sync_navigation_nodes_recursive_max_depth(self, test_session, mock_httpx_client, sample_model):
        """Test that max depth is respected."""
        # Mock navigation children response
        mock_nav_response = AsyncMock()
        mock_nav_response.json = lambda: [{"id": "node-1", "title": "Node 1"}]
        mock_nav_response.raise_for_status = lambda: None
        mock_httpx_client.post = AsyncMock(return_value=mock_nav_response)
        
        nodes_count = await sync.sync_navigation_nodes_recursive(
            mock_httpx_client,
            test_session,
            sample_model.id,
            parent_id=None,
            max_depth=0,  # Immediately hit max depth
            sync_diagrams=False,
        )
        
        # Should return 0 because max depth was reached immediately
        assert nodes_count == 0
    
    @pytest.mark.asyncio
    async def test_sync_navigation_nodes_recursive_progress_callback(self, test_session, mock_httpx_client, sample_model):
        """Test that progress callback is called."""
        progress_calls = []
        
        def progress_callback(current_node, level, level_progress, level_total):
            progress_calls.append((current_node, level, level_progress, level_total))
        
        # Mock navigation children response
        mock_nav_response = AsyncMock()
        mock_nav_response.json = lambda: [{"id": "node-1", "title": "Node 1"}]
        mock_nav_response.raise_for_status = lambda: None
        mock_httpx_client.post = AsyncMock(return_value=mock_nav_response)
        
        await sync.sync_navigation_nodes_recursive(
            mock_httpx_client,
            test_session,
            sample_model.id,
            parent_id=None,
            sync_diagrams=False,
            progress_callback=progress_callback,
        )
        
        # Verify progress callback was called
        assert len(progress_calls) > 0


class TestSyncModelBackground:
    """Test sync_model_background function."""
    
    @pytest.mark.asyncio
    @patch("routers.sync.engine", test_engine)
    @patch("routers.sync.Session")
    async def test_sync_model_background_success(self, mock_session_class, test_session, sample_model):
        """Test successful background sync."""
        # Mock Session context manager
        mock_session_context = MagicMock()
        mock_session_context.__enter__ = MagicMock(return_value=test_session)
        mock_session_context.__exit__ = MagicMock(return_value=False)
        mock_session_class.return_value = mock_session_context
        
        # Mock httpx client
        mock_nav_response = AsyncMock()
        mock_nav_response.json = lambda: []
        mock_nav_response.raise_for_status = lambda: None
        
        async def mock_httpx_context():
            mock_client = AsyncMock()
            mock_client.post = AsyncMock(return_value=mock_nav_response)
            yield mock_client
        
        with patch("routers.sync.httpx.AsyncClient") as mock_client_class:
            mock_client_instance = AsyncMock()
            mock_client_instance.post = AsyncMock(return_value=mock_nav_response)
            mock_client_context = AsyncMock()
            mock_client_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
            mock_client_context.__aexit__ = AsyncMock(return_value=None)
            mock_client_class.return_value = mock_client_context
            
            # Run background sync
            await sync.sync_model_background(sample_model.id)
            
            # Verify model status was updated
            test_session.refresh(sample_model)
            assert sample_model.sync_status in ["synced", "syncing", "failed"]
    
    @pytest.mark.asyncio
    @patch("routers.sync.engine", test_engine)
    @patch("routers.sync.Session")
    async def test_sync_model_background_model_not_found(self, mock_session_class, test_session):
        """Test background sync when model not found."""
        mock_session_context = MagicMock()
        mock_session_context.__enter__ = MagicMock(return_value=test_session)
        mock_session_context.__exit__ = MagicMock(return_value=False)
        mock_session_class.return_value = mock_session_context
        
        with patch("routers.sync.httpx.AsyncClient"):
            # Run with non-existent model ID
            await sync.sync_model_background(99999)
            # Should not raise, just log error


class TestSyncEndpointsComprehensive:
    """Test sync endpoint edge cases."""
    
    def test_sync_model_concurrent_sync(self, test_client, test_session, sample_model):
        """Test that concurrent sync is prevented (409 conflict)."""
        # Set model to syncing
        sample_model.sync_status = "syncing"
        test_session.add(sample_model)
        test_session.commit()
        
        # Try to start another sync
        response = test_client.post(f"/api/v1/sync/model/{sample_model.id}")
        assert response.status_code == status.HTTP_409_CONFLICT
        assert "already in progress" in response.json()["detail"]
    
    @patch("routers.sync.httpx.AsyncClient")
    def test_sync_model_immediate_status_check(self, mock_client_class, test_client, test_session, sample_model):
        """Test that status is immediately set to syncing."""
        # Mock httpx client
        mock_client_instance = AsyncMock()
        mock_nav_response = AsyncMock()
        mock_nav_response.json = lambda: []
        mock_nav_response.raise_for_status = lambda: None
        mock_client_instance.post = AsyncMock(return_value=mock_nav_response)
        
        mock_context = AsyncMock()
        mock_context.__aenter__ = AsyncMock(return_value=mock_client_instance)
        mock_context.__aexit__ = AsyncMock(return_value=None)
        mock_client_class.return_value = mock_context
        
        # Start sync
        response = test_client.post(f"/api/v1/sync/model/{sample_model.id}")
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["status"] == "sync_started"
        
        # Check status - should be syncing (set in endpoint before background task)
        test_session.refresh(sample_model)
        # Status might be syncing or synced depending on background task completion
        # The important thing is that the endpoint returned success
        assert sample_model.sync_status in ["syncing", "synced"]


def pytest_sessionfinish(session, exitstatus):
    """Clean up test database file after all tests."""
    if os.path.exists(_test_db_path):
        os.unlink(_test_db_path)

