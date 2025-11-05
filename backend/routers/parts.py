"""Parts endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List, Dict, Any
from datetime import datetime
import httpx

from db import get_session
from models import Part
from settings import settings

router = APIRouter()

# Determine SSL verification setting
_ssl_verify = settings.ssl_ca_bundle if settings.ssl_ca_bundle else settings.ssl_verify


@router.post("/integration/parts")
async def get_parts(
    body: Dict[str, Any],
    session: Session = Depends(get_session),
):
    """Get part information (always queries live API)."""
    part_numbers = body.get("partNumbers", [])
    
    # Always query live API for parts (volatile data)
    # Note: SSL verification defaults to False for local testing
    # Set SSL_VERIFY=true in production environment
    async with httpx.AsyncClient(verify=_ssl_verify) as client:
        try:
            response = await client.post(
                f"{settings.deere_api_base_url}/api/v1/integration/parts",
                json=body,
                timeout=10.0,
            )
            response.raise_for_status()
            results = response.json()
            
            # Update cache
            for item in results:
                part_number = item.get("partNumber")
                if part_number:
                    stmt = select(Part).where(Part.part_number == part_number)
                    existing = session.exec(stmt).first()
                    
                    if existing:
                        existing.price_info = item.get("priceInfo", {})
                        existing.last_price_check = datetime.utcnow()
                        session.add(existing)
                    else:
                        part = Part(
                            part_number=part_number,
                            part_name=item.get("name", ""),
                            price_info=item.get("priceInfo", {}),
                            last_price_check=datetime.utcnow(),
                        )
                        session.add(part)
            
            session.commit()
            return results
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"External API error: {str(e)}")

