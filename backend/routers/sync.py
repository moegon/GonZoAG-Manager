"""Sync endpoints."""
from fastapi import APIRouter, BackgroundTasks, HTTPException
from sqlmodel import Session, select
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime
import httpx
import asyncio
import logging

from db import get_session, engine
from models import EquipmentModel, NavigationNode, Diagram, Part
from settings import settings

router = APIRouter()
logger = logging.getLogger(__name__)

# Determine SSL verification setting
_ssl_verify = settings.ssl_ca_bundle if settings.ssl_ca_bundle else settings.ssl_verify


async def fetch_navigation_children(
    client: httpx.AsyncClient,
    model_id: int,
    parent_id: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """
    Fetch navigation children from Deere API.
    
    Args:
        client: HTTP client for API calls
        model_id: Equipment model ID
        parent_id: Parent node ID (None for root nodes)
    
    Returns:
        List of navigation node data from API
    """
    try:
        request_body = {"modelId": model_id}
        if parent_id is not None:
            request_body["parentId"] = parent_id
        
        response = await client.post(
            f"{settings.deere_api_base_url}/api/v1/navigation/p/getChildren",
            json=request_body,
            timeout=30.0,
            verify=_ssl_verify,
        )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        logger.error(
            f"Failed to fetch navigation children: model_id={model_id}, "
            f"parent_id={parent_id}, error={str(e)}"
        )
        raise


async def fetch_diagram_data(
    client: httpx.AsyncClient,
    node_id: int,
) -> Optional[Dict[str, Any]]:
    """
    Fetch diagram data from Deere API for a navigation node.
    
    Args:
        client: HTTP client for API calls
        node_id: Navigation node ID
    
    Returns:
        Diagram data from API or None if no diagram exists
    """
    try:
        response = await client.post(
            f"{settings.deere_api_base_url}/api/v1/sidebyside/sidebysidePage",
            json={"nodeId": node_id},
            timeout=30.0,
            verify=_ssl_verify,
        )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        # 404 or similar means no diagram for this node - that's OK
        if e.response.status_code == 404:
            return None
        logger.error(
            f"Failed to fetch diagram data: node_id={node_id}, "
            f"status={e.response.status_code}, error={str(e)}"
        )
        raise
    except httpx.HTTPError as e:
        logger.error(
            f"Failed to fetch diagram data: node_id={node_id}, error={str(e)}"
        )
        raise


def extract_part_numbers(diagram_data: Dict[str, Any]) -> List[str]:
    """
    Extract part numbers from diagram data.
    
    Handles various possible structures:
    - parts[] with partNumber field
    - items[] with partNumber field
    - parts[] with part_number field
    - parts[] as simple strings
    
    Args:
        diagram_data: Diagram JSON data from API
    
    Returns:
        List of part numbers (unique)
    """
    part_numbers = set()  # Use set to avoid duplicates
    
    # Try different possible structures
    if not isinstance(diagram_data, dict):
        return []
    
    # Check for parts array
    parts = diagram_data.get("parts", [])
    if not parts:
        # Try items array
        parts = diagram_data.get("items", [])
    
    if isinstance(parts, list):
        for part in parts:
            if isinstance(part, dict):
                # Try different field names
                part_num = (
                    part.get("partNumber") or
                    part.get("part_number") or
                    part.get("number")
                )
                if part_num and isinstance(part_num, str):
                    part_numbers.add(part_num)
            elif isinstance(part, str):
                # Direct string part number
                part_numbers.add(part)
    
    return list(part_numbers)


async def sync_diagrams_for_node(
    client: httpx.AsyncClient,
    session: Session,
    node_id: int,
) -> Optional[int]:
    """
    Sync diagram data for a navigation node.
    
    Args:
        client: HTTP client for API calls
        session: Database session
        node_id: Navigation node ID
    
    Returns:
        Diagram ID if synced, None if no diagram exists
    """
    try:
        # Check if diagram already exists
        stmt = select(Diagram).where(Diagram.node_id == node_id)
        existing_diagram = session.exec(stmt).first()
        
        # Fetch diagram data from API
        diagram_data = await fetch_diagram_data(client, node_id)
        
        if not diagram_data:
            # No diagram for this node - that's OK
            return None
        
        diagram_name = diagram_data.get("name", "")
        
        if existing_diagram:
            # Update existing diagram
            existing_diagram.diagram_name = diagram_name
            existing_diagram.json_data = diagram_data
            session.add(existing_diagram)
            session.flush()
            return existing_diagram.id
        else:
            # Create new diagram
            new_diagram = Diagram(
                node_id=node_id,
                diagram_name=diagram_name,
                json_data=diagram_data,
                image_base64=None,  # Images will be fetched separately if needed
            )
            session.add(new_diagram)
            session.flush()
            return new_diagram.id
        
    except Exception as e:
        logger.error(
            f"Error syncing diagram for node_id={node_id}: {str(e)}"
        )
        # Don't raise - continue with other nodes
        return None


async def sync_parts_for_diagram(
    client: httpx.AsyncClient,
    session: Session,
    diagram: Diagram,
) -> int:
    """
    Extract part numbers from diagram and sync part data.
    
    Args:
        client: HTTP client for API calls
        session: Database session
        diagram: Diagram object with json_data
    
    Returns:
        Count of parts synced
    """
    try:
        # Extract part numbers from diagram data
        part_numbers = extract_part_numbers(diagram.json_data)
        
        if not part_numbers:
            return 0
        
        # Batch fetch parts (API might have limits, so we'll do in chunks)
        batch_size = 50
        parts_synced = 0
        
        for i in range(0, len(part_numbers), batch_size):
            batch = part_numbers[i:i + batch_size]
            
            try:
                response = await client.post(
                    f"{settings.deere_api_base_url}/api/v1/integration/parts",
                    json={"partNumbers": batch},
                    timeout=30.0,
                    verify=_ssl_verify,
                )
                response.raise_for_status()
                parts_data = response.json()
                
                # Process each part
                for part_data in parts_data:
                    part_number = (
                        part_data.get("partNumber") or
                        part_data.get("part_number")
                    )
                    
                    if not part_number:
                        continue
                    
                    # Check if part already exists
                    stmt = select(Part).where(Part.part_number == part_number)
                    existing_part = session.exec(stmt).first()
                    
                    if existing_part:
                        # Update existing part
                        existing_part.part_name = part_data.get("name", "")
                        existing_part.price_info = part_data.get("priceInfo", {})
                        existing_part.last_price_check = datetime.utcnow()
                        session.add(existing_part)
                    else:
                        # Create new part
                        new_part = Part(
                            part_number=part_number,
                            part_name=part_data.get("name", ""),
                            price_info=part_data.get("priceInfo", {}),
                            last_price_check=datetime.utcnow(),
                        )
                        session.add(new_part)
                    
                    parts_synced += 1
                
                # Small delay between batches
                await asyncio.sleep(0.2)
                
            except httpx.HTTPError as e:
                logger.error(
                    f"Error fetching parts batch: {str(e)}, "
                    f"part_numbers={batch[:5]}..."
                )
                # Continue with next batch
                continue
        
        return parts_synced
        
    except Exception as e:
        logger.error(
            f"Error syncing parts for diagram_id={diagram.id}: {str(e)}"
        )
        return 0


async def sync_navigation_nodes_recursive(
    client: httpx.AsyncClient,
    session: Session,
    model_id: int,
    parent_id: Optional[int] = None,
    max_depth: int = 50,
    current_depth: int = 0,
    sync_diagrams: bool = True,
    progress_callback: Optional[Callable[[str, int, int, int], None]] = None,
) -> int:
    """
    Recursively sync all navigation nodes for a model.
    
    Args:
        client: HTTP client for API calls
        session: Database session
        model_id: Equipment model ID
        parent_id: Parent node ID (None for root nodes)
        max_depth: Maximum recursion depth to prevent infinite loops
        current_depth: Current recursion depth
        sync_diagrams: Whether to sync diagrams and parts for each node
    
    Returns:
        Count of nodes synced at this level and below
    """
    if current_depth >= max_depth:
        logger.warning(
            f"Max depth reached for model_id={model_id}, parent_id={parent_id}"
        )
        return 0
    
    try:
        # Fetch children from API
        children_data = await fetch_navigation_children(client, model_id, parent_id)
        
        if not children_data:
            return 0
        
        nodes_synced = 0
        total_at_level = len(children_data)
        
        # Process each child node
        for idx, child_data in enumerate(children_data):
            node_title = child_data.get("title", "")
            
            # Update progress
            if progress_callback:
                progress_callback(
                    current_node=node_title,
                    level=current_depth,
                    level_progress=idx + 1,
                    level_total=total_at_level,
                )
            
            # Check if node already exists
            stmt = select(NavigationNode).where(
                NavigationNode.model_id == model_id,
                NavigationNode.parent_id == parent_id,
                NavigationNode.node_title == node_title,
            )
            existing_node = session.exec(stmt).first()
            
            if existing_node:
                # Update existing node's json_data
                existing_node.json_data = child_data
                session.add(existing_node)
                session.flush()
                node_id = existing_node.id
            else:
                # Create new node
                new_node = NavigationNode(
                    model_id=model_id,
                    parent_id=parent_id,
                    node_title=node_title,
                    json_data=child_data,
                )
                session.add(new_node)
                session.flush()  # Flush to get the ID
                node_id = new_node.id
            
            nodes_synced += 1
            
            # Phase 2: Sync diagram and parts for this node
            if sync_diagrams:
                try:
                    diagram_id = await sync_diagrams_for_node(
                        client=client,
                        session=session,
                        node_id=node_id,
                    )
                    
                    if diagram_id:
                        # Fetch the diagram to sync parts
                        diagram_stmt = select(Diagram).where(Diagram.id == diagram_id)
                        diagram = session.exec(diagram_stmt).first()
                        
                        if diagram:
                            parts_count = await sync_parts_for_diagram(
                                client=client,
                                session=session,
                                diagram=diagram,
                            )
                            if parts_count > 0:
                                logger.debug(
                                    f"Synced {parts_count} parts for diagram_id={diagram_id}"
                                )
                    
                    # Small delay after diagram/parts sync
                    await asyncio.sleep(0.1)
                except Exception as e:
                    logger.warning(
                        f"Error syncing diagram/parts for node_id={node_id}: {str(e)}"
                    )
                    # Continue with other nodes
            
            # Recursively sync children of this node
            # Small delay to avoid overwhelming the API
            await asyncio.sleep(0.1)
            child_count = await sync_navigation_nodes_recursive(
                client=client,
                session=session,
                model_id=model_id,
                parent_id=node_id,
                max_depth=max_depth,
                current_depth=current_depth + 1,
                sync_diagrams=sync_diagrams,
                progress_callback=progress_callback,
            )
            nodes_synced += child_count
        
        # Commit after processing all children at this level
        session.commit()
        return nodes_synced
        
    except Exception as e:
        logger.error(
            f"Error syncing navigation nodes: model_id={model_id}, "
            f"parent_id={parent_id}, error={str(e)}"
        )
        session.rollback()
        raise


async def sync_model_background(model_id: int):
    """Background task to sync all data for a model."""
    # Note: SSL verification defaults to False for local testing
    # Set SSL_VERIFY=true in production environment
    async with httpx.AsyncClient(verify=_ssl_verify) as client:
        with Session(engine) as session:
            try:
                # Fetch model and set status to syncing
                model = session.get(EquipmentModel, model_id)
                if not model:
                    logger.error(f"Model not found: model_id={model_id}")
                    return
                
                # Update status to syncing with initial progress
                model.sync_status = "syncing"
                model.sync_progress = {
                    "nodes_processed": 0,
                    "nodes_total": 0,  # Will be updated as we discover
                    "current_node": "Starting...",
                    "level": 0,
                }
                session.add(model)
                session.commit()
                
                logger.info(f"Starting sync for model_id={model_id}, model_name={model.model_name}")
                
                # Progress callback function
                def update_progress(current_node: str, level: int, level_progress: int, level_total: int):
                    """Update progress in database."""
                    try:
                        # Get current node count
                        nodes_stmt = select(NavigationNode.id).where(
                            NavigationNode.model_id == model_id
                        )
                        nodes_processed = len(list(session.exec(nodes_stmt).all()))
                        
                        # Update progress (estimate total based on current level progress)
                        progress = {
                            "nodes_processed": nodes_processed,
                            "nodes_total": max(nodes_processed + (level_total - level_progress), nodes_processed),
                            "current_node": current_node,
                            "level": level,
                            "level_progress": level_progress,
                            "level_total": level_total,
                        }
                        
                        model = session.get(EquipmentModel, model_id)
                        if model:
                            model.sync_progress = progress
                            session.add(model)
                            session.commit()
                    except Exception as e:
                        logger.warning(f"Failed to update progress: {str(e)}")
                        # Don't raise - progress updates are non-critical
                
                # Phase 1 & 2: Recursively fetch all navigation nodes, diagrams, and parts
                nodes_count = await sync_navigation_nodes_recursive(
                    client=client,
                    session=session,
                    model_id=model_id,
                    parent_id=None,  # Start with root nodes
                    sync_diagrams=True,  # Enable diagram and parts syncing
                    progress_callback=update_progress,
                )
                
                logger.info(f"Synced {nodes_count} navigation nodes for model_id={model_id}")
                
                # Get counts of diagrams synced for this model
                # Get all node IDs for this model
                nodes_stmt = select(NavigationNode.id).where(
                    NavigationNode.model_id == model_id
                )
                node_ids_list = [node_id for node_id in session.exec(nodes_stmt).all()]
                
                if node_ids_list:
                    # Use column.in_() method for IN clause
                    diagrams_stmt = select(Diagram).where(
                        Diagram.node_id.in_(node_ids_list)  # type: ignore
                    )
                    diagrams_count = len(session.exec(diagrams_stmt).all())
                else:
                    diagrams_count = 0
                
                # Note: Parts are global (not model-specific), so we can't easily count
                # parts per model without additional tracking. For now, just log.
                logger.info(
                    f"Sync summary for model_id={model_id}: "
                    f"{nodes_count} nodes, {diagrams_count} diagrams"
                )
                
                # Update status to synced and last_synced timestamp
                model = session.get(EquipmentModel, model_id)
                if model:
                    model.sync_status = "synced"
                    model.last_synced = datetime.utcnow()
                    # Final progress update
                    model.sync_progress = {
                        "nodes_processed": nodes_count,
                        "nodes_total": nodes_count,
                        "current_node": "Complete",
                        "level": 0,
                        "completed": True,
                    }
                    session.add(model)
                    session.commit()
                    logger.info(f"Sync completed for model_id={model_id}")
                
            except Exception as e:
                logger.error(f"Sync failed for model_id={model_id}: {str(e)}")
                # Update status to failed
                try:
                    model = session.get(EquipmentModel, model_id)
                    if model:
                        model.sync_status = "failed"
                        session.add(model)
                        session.commit()
                except Exception as update_error:
                    logger.error(f"Failed to update sync status: {str(update_error)}")


@router.post("/sync/model/{model_id}")
async def sync_model(
    model_id: int,
    background_tasks: BackgroundTasks,
):
    """Start background sync for a model."""
    with Session(engine) as session:
        model = session.get(EquipmentModel, model_id)
        if not model:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Concurrency control: Check if sync already in progress
        if model.sync_status == "syncing":
            raise HTTPException(
                status_code=409,
                detail=f"Sync already in progress for model {model_id}"
            )
        
        # Set status to syncing immediately
        model.sync_status = "syncing"
        session.add(model)
        session.commit()
    
    # Start background task
    background_tasks.add_task(sync_model_background, model_id)
    
    return {"status": "sync_started", "model_id": model_id}


@router.get("/sync/model/{model_id}/status")
async def get_sync_status(model_id: int):
    """Get sync status for a model."""
    with Session(engine) as session:
        model = session.get(EquipmentModel, model_id)
        if not model:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Count nodes, diagrams, and parts for this model
        nodes_stmt = select(NavigationNode.id).where(
            NavigationNode.model_id == model_id
        )
        node_ids_list = [node_id for node_id in session.exec(nodes_stmt).all()]
        
        diagrams_count = 0
        if node_ids_list:
            diagrams_stmt = select(Diagram).where(
                Diagram.node_id.in_(node_ids_list)  # type: ignore
            )
            diagrams_count = len(session.exec(diagrams_stmt).all())
        
        return {
            "model_id": model_id,
            "model_name": model.model_name,
            "sync_status": model.sync_status,
            "last_synced": model.last_synced.isoformat() if model.last_synced else None,
            "sync_progress": model.sync_progress,
            "stats": {
                "nodes_count": len(node_ids_list),
                "diagrams_count": diagrams_count,
            },
        }

