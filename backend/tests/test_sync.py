"""Tests for sync endpoints."""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine, SQLModel
from datetime import datetime, timezone
from unittest.mock import patch, AsyncMock

from main import app
from db import get_session, engine as db_engine
from models import EquipmentModel

# Monkey patch the engine in db module to use test engine
import db


# Create a test database engine
import tempfile
import os
_test_db_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
_test_db_path = _test_db_file.name
_test_db_file.close()

test_engine = create_engine(f"sqlite:///{_test_db_path}", connect_args={"check_same_thread": False})


def get_test_session():
    """Get test database session."""
    # Import all models to ensure they're registered
    from models import EquipmentModel, NavigationNode, Diagram, Part
    # Get the current global test_engine (may have been reassigned in setup_method)
    global test_engine
    # Just ensure tables exist (setup_method creates them with correct schema)
    SQLModel.metadata.create_all(test_engine)
    with Session(test_engine) as session:
        yield session


class TestSyncEndpoints:
    """Test suite for sync endpoints."""
    
    def setup_method(self):
        """Set up test database before each test."""
        # Import all models to ensure they're registered
        from models import EquipmentModel, NavigationNode, Diagram, Part
        global test_engine
        
        # Dispose and delete old database file to ensure fresh schema
        try:
            test_engine.dispose()
        except:
            pass
        if os.path.exists(_test_db_path):
            os.unlink(_test_db_path)
        test_engine = create_engine(f"sqlite:///{_test_db_path}", connect_args={"check_same_thread": False})
        
        # Force drop and recreate tables with latest schema
        # Clear any cached metadata first
        SQLModel.metadata.clear()
        # Re-import to register models with fresh metadata
        import importlib
        import models
        importlib.reload(models)
        from models import EquipmentModel, NavigationNode, Diagram, Part
        
        # Now create tables with fresh schema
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
        except Exception as e:
            # If inspection fails, table might not exist - create it
            SQLModel.metadata.create_all(test_engine)
        
        # Override dependency for this test class
        app.dependency_overrides[get_session] = get_test_session
        
        # Override engine in db module and sync router
        import routers.sync as sync_module
        db.engine = test_engine
        sync_module.engine = test_engine
        
        # Create a test model
        with Session(test_engine) as session:
            model = EquipmentModel(
                model_name="Test Model",
                json_data={"name": "Test Model", "id": "123"},
                sync_status="not_synced",
            )
            session.add(model)
            session.commit()
            session.refresh(model)
            self.model_id = model.id
    
    def teardown_method(self):
        """Clean up after each test."""
        app.dependency_overrides.clear()
        # Restore original engine
        import db
        import routers.sync as sync_module
        db.engine = db_engine
        sync_module.engine = db_engine
    
    def test_sync_model_not_found(self):
        """Test sync endpoint returns 404 for non-existent model."""
        client = TestClient(app)
        response = client.post("/api/v1/sync/model/99999")
        assert response.status_code == 404
    
    def test_sync_model_starts_sync(self):
        """Test sync endpoint starts sync process."""
        client = TestClient(app)
        response = client.post(f"/api/v1/sync/model/{self.model_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "sync_started"
        assert data["model_id"] == self.model_id
        
        # Verify status was set to syncing
        with Session(test_engine) as session:
            model = session.get(EquipmentModel, self.model_id)
            assert model is not None
            # Status might be syncing or synced depending on background task completion
            assert model.sync_status in ["syncing", "synced", "failed"]
    
    def test_get_sync_status(self):
        """Test getting sync status."""
        client = TestClient(app)
        response = client.get(f"/api/v1/sync/model/{self.model_id}/status")
        assert response.status_code == 200
        data = response.json()
        assert data["model_id"] == self.model_id
        assert data["model_name"] == "Test Model"
        assert "sync_status" in data
        assert "last_synced" in data
        assert "stats" in data
        assert "nodes_count" in data["stats"]
        assert "diagrams_count" in data["stats"]
    
    def test_get_sync_status_not_found(self):
        """Test sync status endpoint returns 404 for non-existent model."""
        client = TestClient(app)
        response = client.get("/api/v1/sync/model/99999/status")
        assert response.status_code == 404
