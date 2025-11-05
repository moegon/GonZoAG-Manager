"""Database browser endpoints for Admin UI."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import List, Type
from pydantic import BaseModel

from db import get_session
from models import EquipmentModel, NavigationNode, Diagram, Part

router = APIRouter()


class PaginatedResponse(BaseModel):
    """Paginated response model."""
    items: List[dict]
    total: int
    limit: int
    offset: int


def _paginate_query(
    session: Session,
    model: Type,
    limit: int = 100,
    offset: int = 0,
) -> PaginatedResponse:
    """Execute paginated query and return results."""
    # Validate pagination parameters
    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 1000"
        )
    if offset < 0:
        raise HTTPException(
            status_code=400,
            detail="Offset must be non-negative"
        )
    
    try:
        # Get total count - count primary key column
        count_stmt = select(func.count(model.id))
        total = session.exec(count_stmt).one()
        
        # Get paginated items
        stmt = select(model).order_by(model.id).offset(offset).limit(limit)
        items_result = session.exec(stmt).all()
        
        # Convert SQLModel instances to dicts
        items = [item.model_dump(mode='json') for item in items_result]
        
        return PaginatedResponse(
            items=items,
            total=total,
            limit=limit,
            offset=offset,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )


@router.get("/db/models", response_model=PaginatedResponse)
async def get_models(
    limit: int = Query(default=100, ge=1, le=1000, description="Number of items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
    session: Session = Depends(get_session),
):
    """List all cached equipment models."""
    return _paginate_query(session, EquipmentModel, limit=limit, offset=offset)


@router.get("/db/nodes", response_model=PaginatedResponse)
async def get_nodes(
    limit: int = Query(default=100, ge=1, le=1000, description="Number of items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
    session: Session = Depends(get_session),
):
    """List all navigation nodes."""
    return _paginate_query(session, NavigationNode, limit=limit, offset=offset)


@router.get("/db/diagrams", response_model=PaginatedResponse)
async def get_diagrams(
    limit: int = Query(default=100, ge=1, le=1000, description="Number of items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
    session: Session = Depends(get_session),
):
    """List all diagrams."""
    return _paginate_query(session, Diagram, limit=limit, offset=offset)


@router.get("/db/parts", response_model=PaginatedResponse)
async def get_parts(
    limit: int = Query(default=100, ge=1, le=1000, description="Number of items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
    session: Session = Depends(get_session),
):
    """List all cached parts."""
    return _paginate_query(session, Part, limit=limit, offset=offset)

