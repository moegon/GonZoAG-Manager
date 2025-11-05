"""Tests for database browser endpoints."""
from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine, SQLModel
from datetime import datetime, timezone

from main import app
from db import get_session
from models import EquipmentModel, NavigationNode, Diagram, Part


# Create a test database engine with thread safety enabled
# Using a file-based database instead of :memory: because :memory: creates
# a separate database per connection, making tables invisible across connections
import tempfile
import os
_test_db_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
_test_db_path = _test_db_file.name
_test_db_file.close()
test_engine = create_engine(f"sqlite:///{_test_db_path}", connect_args={"check_same_thread": False})


def get_test_session():
    """Get test database session."""
    # Ensure tables exist before creating session
    # Import all models to ensure they're registered
    from models import EquipmentModel, NavigationNode, Diagram, Part
    # Don't drop/recreate here - let setup_method handle it
    SQLModel.metadata.create_all(test_engine)
    with Session(test_engine) as session:
        yield session


# Override the dependency
app.dependency_overrides[get_session] = get_test_session


def setup_test_db():
    """Create tables and add test data."""
    # Import all models to ensure they're registered
    from models import EquipmentModel, NavigationNode, Diagram, Part
    SQLModel.metadata.drop_all(test_engine)
    SQLModel.metadata.create_all(test_engine)
    
    with Session(test_engine) as session:
        # Create test equipment model
        model = EquipmentModel(
            model_name="Test Model",
            json_data={"name": "Test Model", "id": "123"},
            last_synced=datetime.now(timezone.utc),
        )
        session.add(model)
        session.commit()
        session.refresh(model)
        
        # Create test navigation node
        node = NavigationNode(
            model_id=model.id,
            parent_id=None,
            node_title="Test Node",
            json_data={"title": "Test Node", "id": "node1"},
        )
        session.add(node)
        session.commit()
        session.refresh(node)
        
        # Create test diagram
        diagram = Diagram(
            node_id=node.id,
            diagram_name="Test Diagram",
            image_base64=None,
            json_data={"name": "Test Diagram", "id": "diag1"},
        )
        session.add(diagram)
        session.commit()
        session.refresh(diagram)
        
        # Create test part
        part = Part(
            part_number="PART123",
            part_name="Test Part",
            price_info={"price": 99.99, "currency": "USD"},
            last_price_check=datetime.now(timezone.utc),
        )
        session.add(part)
        session.commit()
        
        return model.id, node.id, diagram.id, part.id


client = TestClient(app)


class TestDatabaseBrowserEndpoints:
    """Test suite for database browser endpoints."""
    
    def setup_method(self):
        """Set up test database before each test."""
        # Import all models to ensure they're registered
        from models import EquipmentModel, NavigationNode, Diagram, Part
        # Clean up and recreate tables for each test
        test_engine.dispose()
        SQLModel.metadata.drop_all(test_engine)
        SQLModel.metadata.create_all(test_engine)
        self.model_id, self.node_id, self.diagram_id, self.part_id = setup_test_db()
    
    def test_get_models_success(self):
        """Test GET /api/v1/db/models returns paginated response."""
        response = client.get("/api/v1/db/models")
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "items" in data
        assert "total" in data
        assert "limit" in data
        assert "offset" in data
        
        # Verify pagination defaults
        assert data["limit"] == 100
        assert data["offset"] == 0
        assert data["total"] >= 1
        
        # Verify items structure
        assert len(data["items"]) >= 1
        model = data["items"][0]
        assert "id" in model
        assert "model_name" in model
        assert "json_data" in model
        assert "last_synced" in model
    
    def test_get_models_pagination(self):
        """Test GET /api/v1/db/models with pagination parameters."""
        response = client.get("/api/v1/db/models?limit=1&offset=0")
        
        assert response.status_code == 200
        data = response.json()
        assert data["limit"] == 1
        assert data["offset"] == 0
        assert len(data["items"]) <= 1
    
    def test_get_nodes_success(self):
        """Test GET /api/v1/db/nodes returns paginated response."""
        response = client.get("/api/v1/db/nodes")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "items" in data
        assert "total" in data
        assert len(data["items"]) >= 1
        
        node = data["items"][0]
        assert "id" in node
        assert "model_id" in node
        assert "node_title" in node
        assert "json_data" in node
    
    def test_get_diagrams_success(self):
        """Test GET /api/v1/db/diagrams returns paginated response."""
        response = client.get("/api/v1/db/diagrams")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "items" in data
        assert "total" in data
        assert len(data["items"]) >= 1
        
        diagram = data["items"][0]
        assert "id" in diagram
        assert "node_id" in diagram
        assert "diagram_name" in diagram
        assert "json_data" in diagram
    
    def test_get_parts_success(self):
        """Test GET /api/v1/db/parts returns paginated response."""
        response = client.get("/api/v1/db/parts")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "items" in data
        assert "total" in data
        assert len(data["items"]) >= 1
        
        part = data["items"][0]
        assert "id" in part
        assert "part_number" in part
        assert "part_name" in part
        assert "price_info" in part
    
    def test_pagination_limit_validation_min(self):
        """Test that limit < 1 returns validation error."""
        response = client.get("/api/v1/db/models?limit=0")
        
        # FastAPI returns 422 for Pydantic validation errors (before our custom validation)
        assert response.status_code == 422
        # Verify it's a validation error
        detail = response.json()["detail"]
        assert any("limit" in str(item).lower() for item in detail) or "limit" in str(detail).lower()
    
    def test_pagination_limit_validation_max(self):
        """Test that limit > 1000 returns validation error."""
        response = client.get("/api/v1/db/models?limit=1001")
        
        # FastAPI returns 422 for Pydantic validation errors (before our custom validation)
        assert response.status_code == 422
        # Verify it's a validation error
        detail = response.json()["detail"]
        assert any("limit" in str(item).lower() for item in detail) or "limit" in str(detail).lower()
    
    def test_pagination_offset_validation(self):
        """Test that negative offset returns validation error."""
        response = client.get("/api/v1/db/models?offset=-1")
        
        # FastAPI returns 422 for Pydantic validation errors (before our custom validation)
        assert response.status_code == 422
        # Verify it's a validation error
        detail = response.json()["detail"]
        assert any("offset" in str(item).lower() for item in detail) or "offset" in str(detail).lower()
    
    def test_pagination_valid_range(self):
        """Test valid pagination parameters work correctly."""
        response = client.get("/api/v1/db/models?limit=50&offset=0")
        
        assert response.status_code == 200
        data = response.json()
        assert data["limit"] == 50
        assert data["offset"] == 0
    
    def test_empty_database_returns_empty_items(self):
        """Test that endpoint handles pagination beyond available data."""
        # This verifies the endpoint structure works even when offset exceeds data
        response = client.get("/api/v1/db/models?limit=1&offset=999")
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert isinstance(data["items"], list)
        # Should return empty list if offset exceeds total
        assert len(data["items"]) == 0 or data["total"] > 999
    
    def test_all_endpoints_return_same_structure(self):
        """Test that all endpoints return consistent paginated structure."""
        endpoints = [
            "/api/v1/db/models",
            "/api/v1/db/nodes",
            "/api/v1/db/diagrams",
            "/api/v1/db/parts",
        ]
        
        for endpoint in endpoints:
            response = client.get(endpoint)
            assert response.status_code == 200, f"{endpoint} failed"
            data = response.json()
            
            # Verify consistent structure
            assert "items" in data
            assert "total" in data
            assert "limit" in data
            assert "offset" in data
            assert isinstance(data["items"], list)
            assert isinstance(data["total"], int)
            assert isinstance(data["limit"], int)
            assert isinstance(data["offset"], int)


def cleanup_test_db():
    """Clean up test database file after all tests."""
    try:
        if os.path.exists(_test_db_path):
            os.unlink(_test_db_path)
    except Exception:
        pass  # Ignore cleanup errors


# Register cleanup function
import atexit
atexit.register(cleanup_test_db)

