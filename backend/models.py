"""Database models."""
from datetime import datetime
from typing import Optional

from sqlmodel import JSON, Column, DateTime, Field, Relationship, SQLModel


class EquipmentModel(SQLModel, table=True):
    """Equipment model from Deere catalog."""

    __tablename__ = "equipment_model"

    id: Optional[int] = Field(default=None, primary_key=True)
    model_name: str = Field(index=True)
    json_data: dict = Field(sa_column=Column(JSON))
    last_synced: Optional[datetime] = Field(
        default=None, sa_column=Column(DateTime, default=datetime.utcnow)
    )
    sync_status: Optional[str] = Field(
        default="not_synced", index=True
    )  # Values: "not_synced", "syncing", "synced", "failed"
    sync_progress: Optional[dict] = Field(
        default=None, sa_column=Column(JSON)
    )  # Progress tracking: {"nodes_processed": 100, "nodes_total": 500, "current_node": "Engine"}


class NavigationNode(SQLModel, table=True):
    """Navigation node in the catalog tree."""

    __tablename__ = "navigation_node"

    id: Optional[int] = Field(default=None, primary_key=True)
    model_id: int = Field(foreign_key="equipment_model.id")
    parent_id: Optional[int] = Field(default=None, foreign_key="navigation_node.id")
    node_title: str
    json_data: dict = Field(sa_column=Column(JSON))


class Diagram(SQLModel, table=True):
    """Diagram associated with a navigation node."""

    __tablename__ = "diagram"

    id: Optional[int] = Field(default=None, primary_key=True)
    node_id: int = Field(foreign_key="navigation_node.id")
    diagram_name: str
    image_base64: Optional[str] = None
    json_data: dict = Field(sa_column=Column(JSON))


class Part(SQLModel, table=True):
    """Part information."""

    __tablename__ = "part"

    id: Optional[int] = Field(default=None, primary_key=True)
    part_number: str = Field(index=True)
    part_name: str
    price_info: dict = Field(sa_column=Column(JSON))
    last_price_check: Optional[datetime] = Field(
        default=None, sa_column=Column(DateTime, default=datetime.utcnow)
    )

