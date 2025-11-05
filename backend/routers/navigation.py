"""Navigation endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List, Dict, Any
import httpx

from db import get_session
from models import NavigationNode
from settings import settings

router = APIRouter()

# Determine SSL verification setting
_ssl_verify = settings.ssl_ca_bundle if settings.ssl_ca_bundle else settings.ssl_verify


@router.post("/navigation/p/getChildren")
async def get_children(
    body: Dict[str, Any],
    session: Session = Depends(get_session),
):
    """Get children of a navigation node."""
    # Check cache first
    model_id = body.get("modelId")
    parent_id = body.get("parentId")
    
    if parent_id:
        stmt = select(NavigationNode).where(
            NavigationNode.model_id == model_id,
            NavigationNode.parent_id == parent_id,
        )
    else:
        stmt = select(NavigationNode).where(
            NavigationNode.model_id == model_id,
            NavigationNode.parent_id.is_(None),
        )
    
    cached = session.exec(stmt).all()
    
    if cached:
        return [node.json_data for node in cached]
    
    # Query live API
    # Note: SSL verification defaults to False for local testing
    # Set SSL_VERIFY=true in production environment
    async with httpx.AsyncClient(verify=_ssl_verify) as client:
        try:
            response = await client.post(
                f"{settings.deere_api_base_url}/api/v1/navigation/p/getChildren",
                json=body,
                timeout=10.0,
            )
            response.raise_for_status()
            results = response.json()
            
            # Cache results
            for item in results:
                node = NavigationNode(
                    model_id=model_id,
                    parent_id=parent_id,
                    node_title=item.get("title", ""),
                    json_data=item,
                )
                session.add(node)
            session.commit()
            
            return results
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"External API error: {str(e)}")

