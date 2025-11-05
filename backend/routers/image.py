"""Image endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import Dict, Any
import httpx
import base64

from db import get_session
from models import Diagram
from settings import settings

router = APIRouter()

# Determine SSL verification setting
_ssl_verify = settings.ssl_ca_bundle if settings.ssl_ca_bundle else settings.ssl_verify


@router.post("/image/getImage")
async def get_image(
    body: Dict[str, Any],
    session: Session = Depends(get_session),
):
    """Get image by ID."""
    iid = body.get("iid")
    
    # Check cache
    stmt = select(Diagram).where(Diagram.id == body.get("diagramId"))
    cached = session.exec(stmt).first()
    
    if cached and cached.image_base64:
        return {"image": cached.image_base64}
    
    # Query live API
    # Note: SSL verification defaults to False for local testing
    # Set SSL_VERIFY=true in production environment
    async with httpx.AsyncClient(verify=_ssl_verify) as client:
        try:
            response = await client.post(
                f"{settings.deere_api_base_url}/api/v1/image/getImage",
                json=body,
                timeout=10.0,
            )
            response.raise_for_status()
            result = response.json()
            
            # Cache image if we have the diagram
            if cached:
                cached.image_base64 = result.get("image", "")
                session.add(cached)
                session.commit()
            
            return result
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"External API error: {str(e)}")

