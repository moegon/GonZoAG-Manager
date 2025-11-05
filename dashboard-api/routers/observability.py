"""Observability endpoints."""
from fastapi import APIRouter, Depends, Query
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import statistics

from clients.jaeger import jaeger_client
from security import auth_required

router = APIRouter()


@router.get("/services")
async def get_services(
    _user: Optional[dict] = Depends(auth_required()),
):
    """Get list of all services."""
    services = await jaeger_client.get_services()
    return {"data": services}


@router.get("/traces")
async def search_traces(
    service: Optional[str] = Query(None),
    lookback: Optional[str] = Query(None),
    start: Optional[int] = Query(None),
    end: Optional[int] = Query(None),
    limit: int = Query(20),
    tags: Optional[str] = Query(None),
    minDuration: Optional[str] = Query(None),
    maxDuration: Optional[str] = Query(None),
    operation: Optional[str] = Query(None),
    _user: Optional[dict] = Depends(auth_required()),
):
    """Search for traces."""
    # Parse tags if provided as query string
    tags_dict: Optional[Dict[str, str]] = None
    if tags:
        # Simple parsing - in production, use proper query string parsing
        tags_dict = {}
        for pair in tags.split(","):
            if "=" in pair:
                key, value = pair.split("=", 1)
                tags_dict[key.strip()] = value.strip()
    
    result = await jaeger_client.search_traces(
        service=service,
        lookback=lookback,
        start=start,
        end=end,
        limit=limit,
        tags=tags_dict,
        min_duration=minDuration,
        max_duration=maxDuration,
        operation=operation,
    )
    return result


@router.get("/traces/{trace_id}")
async def get_trace(
    trace_id: str,
    _user: Optional[dict] = Depends(auth_required()),
):
    """Get trace by ID."""
    result = await jaeger_client.get_trace(trace_id)
    return result


@router.get("/metrics/summary")
async def get_metrics_summary(
    service: Optional[str] = Query(None),
    lookback: str = Query("1h"),
    _user: Optional[dict] = Depends(auth_required()),
):
    """Get aggregated metrics for a service."""
    # Fetch recent traces
    traces_result = await jaeger_client.search_traces(
        service=service,
        lookback=lookback,
        limit=1000,  # Get more traces for better metrics
    )
    
    traces = traces_result.get("data", [])
    
    if not traces:
        return {
            "request_rate": 0,
            "error_rate": 0,
            "p50_latency_ms": 0,
            "p95_latency_ms": 0,
            "p99_latency_ms": 0,
        }
    
    # Calculate metrics
    durations = []
    error_count = 0
    total_count = len(traces)
    
    for trace in traces:
        if not trace or not isinstance(trace, list):
            continue
        
        for span in trace:
            if isinstance(span, dict):
                duration = span.get("duration", 0)
                if duration:
                    durations.append(duration / 1000)  # Convert to ms
                
                tags = span.get("tags", [])
                for tag in tags:
                    if isinstance(tag, dict) and tag.get("key") == "error":
                        error_count += 1
                        break
    
    # Calculate percentiles
    durations_sorted = sorted(durations) if durations else [0]
    p50 = statistics.median(durations_sorted) if durations_sorted else 0
    p95_idx = int(len(durations_sorted) * 0.95)
    p95 = durations_sorted[p95_idx] if p95_idx < len(durations_sorted) else durations_sorted[-1] if durations_sorted else 0
    p99_idx = int(len(durations_sorted) * 0.99)
    p99 = durations_sorted[p99_idx] if p99_idx < len(durations_sorted) else durations_sorted[-1] if durations_sorted else 0
    
    # Calculate request rate (requests per second)
    # Approximate based on lookback period
    lookback_seconds = 3600  # Default 1 hour
    if lookback.endswith("h"):
        lookback_seconds = int(lookback[:-1]) * 3600
    elif lookback.endswith("m"):
        lookback_seconds = int(lookback[:-1]) * 60
    
    request_rate = total_count / lookback_seconds if lookback_seconds > 0 else 0
    error_rate = (error_count / total_count * 100) if total_count > 0 else 0
    
    return {
        "request_rate": round(request_rate, 2),
        "error_rate": round(error_rate, 2),
        "p50_latency_ms": round(p50, 2),
        "p95_latency_ms": round(p95, 2),
        "p99_latency_ms": round(p99, 2),
    }

