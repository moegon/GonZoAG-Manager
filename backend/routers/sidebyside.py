"""Side-by-side diagram endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import Dict, Any
import httpx

from db import get_session
from models import Diagram
from settings import settings

router = APIRouter()

# Determine SSL verification setting
_ssl_verify = settings.ssl_ca_bundle if settings.ssl_ca_bundle else settings.ssl_verify


@router.post("/sidebyside/sidebysidePage")
async def get_sidebyside_page(
    body: Dict[str, Any],
    session: Session = Depends(get_session),
):
    """Get side-by-side diagram page data."""
    node_id = body.get("nodeId")
    
    # Check cache
    stmt = select(Diagram).where(Diagram.node_id == node_id)
    cached = session.exec(stmt).first()
    
    if cached and cached.json_data:
        return cached.json_data
    
    # Query live API
    # Note: SSL verification defaults to False for local testing
    # Set SSL_VERIFY=true in production environment
    async with httpx.AsyncClient(verify=_ssl_verify) as client:
        try:
            response = await client.post(
                f"{settings.deere_api_base_url}/api/v1/sidebyside/sidebysidePage",
                json=body,
                timeout=10.0,
            )
            response.raise_for_status()
            result = response.json()
            
            # Cache result
            diagram = Diagram(
                node_id=node_id,
                diagram_name=result.get("name", ""),
                json_data=result,
            )
            session.add(diagram)
            session.commit()
            
            return result
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"External API error: {str(e)}")

