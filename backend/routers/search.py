"""Search endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
import httpx

from db import get_session
from models import EquipmentModel
from settings import settings

# Determine SSL verification setting
_ssl_verify = settings.ssl_ca_bundle if settings.ssl_ca_bundle else settings.ssl_verify

router = APIRouter()


@router.get("/search/model")
async def search_model(q: str, session: Session = Depends(get_session)):
    """Search for equipment models."""
    # Check cache first
    stmt = select(EquipmentModel).where(EquipmentModel.model_name.contains(q))
    cached = session.exec(stmt).all()
    
    if cached:
        return [model.json_data for model in cached]
    
    # Query live API
    # Note: SSL verification defaults to False for local testing
    # Set SSL_VERIFY=true in production environment
    async with httpx.AsyncClient(verify=_ssl_verify) as client:
        try:
            response = await client.post(
                f"{settings.deere_api_base_url}/api/v1/search/model",
                json={"q": q},
                timeout=10.0,
            )
            response.raise_for_status()
            results = response.json()
            
            # Cache results
            for item in results:
                model = EquipmentModel(
                    model_name=item.get("name", ""),
                    json_data=item,
                )
                session.add(model)
            session.commit()
            
            return results
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"External API error: {str(e)}")

