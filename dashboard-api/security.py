"""Security and authentication utilities."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from settings import settings

security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> Optional[dict]:
    """
    Get current authenticated user.
    Returns None if auth is disabled or if no credentials provided.
    """
    if settings.auth_mode == "none":
        return None
    
    if settings.auth_mode == "oauth2":
        # OAuth2 validation would go here
        # For MVP, we'll implement a basic check
        if not credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
                headers={"WWW-Authenticate": "Bearer"},
            )
        # In production, validate the token with the OAuth2 issuer
        # For now, return a placeholder
        return {"sub": "user", "email": "user@example.com"}
    
    # API key auth (if implemented)
    if settings.dashboard_api_key:
        if not credentials or credentials.credentials != settings.dashboard_api_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API key",
            )
    
    return None


def auth_required():
    """Dependency to require authentication (if enabled)."""
    async def _auth_check(user: Optional[dict] = Depends(get_current_user)):
        if settings.auth_mode != "none" and user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )
        return user
    return _auth_check

