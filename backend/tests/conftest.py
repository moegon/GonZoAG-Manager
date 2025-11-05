"""Pytest configuration and fixtures."""
import pytest
import tempfile
import os
import sys
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from sqlmodel import Session, create_engine, SQLModel
from fastapi.testclient import TestClient

from main import app
from db import get_session
from models import EquipmentModel, NavigationNode, Diagram, Part
from datetime import datetime, timezone


# Create a test database engine
_test_db_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
_test_db_path = _test_db_file.name
_test_db_file.close()
test_engine = create_engine(f"sqlite:///{_test_db_path}", connect_args={"check_same_thread": False})


@pytest.fixture(scope="function")
def test_session():
    """Get test database session."""
    # Clean up before each test
    SQLModel.metadata.drop_all(test_engine)
    # Import all models to ensure they're registered
    from models import EquipmentModel, NavigationNode, Diagram, Part
    # Create all tables with latest schema
    SQLModel.metadata.create_all(test_engine)
    
    with Session(test_engine) as session:
        yield session


@pytest.fixture(scope="function")
def test_client(test_session):
    """Get test FastAPI client with database override."""
    # Override the dependency
    def get_test_session():
        yield test_session
    
    app.dependency_overrides[get_session] = get_test_session
    
    client = TestClient(app)
    yield client
    
    # Clean up
    app.dependency_overrides.clear()


@pytest.fixture
def sample_model(test_session):
    """Create a sample equipment model."""
    model = EquipmentModel(
        model_name="Test Model",
        json_data={"name": "Test Model", "id": "123"},
        last_synced=datetime.now(timezone.utc),
    )
    test_session.add(model)
    test_session.commit()
    test_session.refresh(model)
    return model


@pytest.fixture
def sample_node(test_session, sample_model):
    """Create a sample navigation node."""
    node = NavigationNode(
        model_id=sample_model.id,
        node_id="node-1",
        node_title="Test Node",  # Use node_title not node_name
        parent_id=None,
        json_data={"id": "node-1", "title": "Test Node"},
    )
    test_session.add(node)
    test_session.commit()
    test_session.refresh(node)
    return node


@pytest.fixture
def sample_diagram(test_session, sample_model, sample_node):
    """Create a sample diagram."""
    diagram = Diagram(
        node_id=sample_node.id,
        diagram_name="Test Diagram",
        json_data={"id": "diagram-1", "name": "Test Diagram"},
    )
    test_session.add(diagram)
    test_session.commit()
    test_session.refresh(diagram)
    return diagram


@pytest.fixture
def sample_part(test_session, sample_diagram):
    """Create a sample part."""
    part = Part(
        part_number="PART-123",
        part_name="Test Part",
        price_info={},  # Required field
    )
    test_session.add(part)
    test_session.commit()
    test_session.refresh(part)
    return part


def pytest_sessionfinish(session, exitstatus):
    """Clean up test database file after all tests."""
    if os.path.exists(_test_db_path):
        os.unlink(_test_db_path)

