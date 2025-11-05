"""Jaeger Query API client."""
import httpx
from typing import Dict, Any, Optional, List
from settings import settings


class JaegerClient:
    """Client for interacting with Jaeger Query API."""

    def __init__(self, base_url: Optional[str] = None):
        """Initialize Jaeger client."""
        self.base_url = base_url or settings.jaeger_query_base_url
        self.client = httpx.AsyncClient(timeout=30.0)

    async def get_services(self) -> List[str]:
        """Get list of all services."""
        response = await self.client.get(f"{self.base_url}/services")
        response.raise_for_status()
        return response.json().get("data", [])

    async def search_traces(
        self,
        service: Optional[str] = None,
        lookback: Optional[str] = None,
        start: Optional[int] = None,
        end: Optional[int] = None,
        limit: int = 20,
        tags: Optional[Dict[str, str]] = None,
        min_duration: Optional[str] = None,
        max_duration: Optional[str] = None,
        operation: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Search for traces."""
        params: Dict[str, Any] = {"limit": limit}
        
        if service:
            params["service"] = service
        if lookback:
            params["lookback"] = lookback
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        if tags:
            params["tags"] = tags
        if min_duration:
            params["minDuration"] = min_duration
        if max_duration:
            params["maxDuration"] = max_duration
        if operation:
            params["operation"] = operation

        response = await self.client.get(f"{self.base_url}/traces", params=params)
        response.raise_for_status()
        return response.json()

    async def get_trace(self, trace_id: str) -> Dict[str, Any]:
        """Get trace by ID."""
        response = await self.client.get(f"{self.base_url}/traces/{trace_id}")
        response.raise_for_status()
        return response.json()

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


# Global client instance
jaeger_client = JaegerClient()

