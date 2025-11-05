"""Tests for observability endpoints."""
import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock

# Add the dashboard-api directory to Python path
dashboard_api_dir = Path(__file__).parent.parent
sys.path.insert(0, str(dashboard_api_dir))


def test_get_services(test_client, mock_jaeger_client):
    """Test getting services."""
    mock_jaeger_client.get_services = AsyncMock(return_value=["service1", "service2"])
    
    response = test_client.get("/api/services")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert len(data["data"]) == 2


def test_search_traces(test_client, mock_jaeger_client):
    """Test searching for traces."""
    mock_jaeger_client.search_traces = AsyncMock(return_value={
        "data": [[{"traceID": "trace-123", "spans": []}]]
    })
    
    response = test_client.get(
        "/api/traces?service=test-service&lookback=1h"
    )
    assert response.status_code == 200
    data = response.json()
    assert "data" in data


def test_get_trace(test_client, mock_jaeger_client):
    """Test getting a trace by ID."""
    mock_jaeger_client.get_trace = AsyncMock(return_value={
        "data": [{"traceID": "trace-123", "spans": []}]
    })
    
    response = test_client.get("/api/traces/trace-123")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data


def test_get_metrics_summary(test_client, mock_jaeger_client):
    """Test getting metrics summary."""
    # Mock traces with durations and error tags
    mock_traces = {
        "data": [
            [
                {
                    "traceID": "trace-1",
                    "spans": [
                        {
                            "duration": 1000000,  # 1ms in microseconds
                            "tags": []
                        },
                        {
                            "duration": 2000000,  # 2ms
                            "tags": [{"key": "error", "value": "true"}]
                        }
                    ]
                },
                {
                    "traceID": "trace-2",
                    "spans": [
                        {
                            "duration": 3000000,  # 3ms
                            "tags": []
                        }
                    ]
                }
            ]
        ]
    }
    
    mock_jaeger_client.search_traces = AsyncMock(return_value=mock_traces)
    
    response = test_client.get(
        "/api/metrics/summary?service=test-service&lookback=1h"
    )
    assert response.status_code == 200
    data = response.json()
    assert "request_rate" in data
    assert "error_rate" in data
    assert "p95_latency_ms" in data
    assert "p99_latency_ms" in data


def test_get_metrics_summary_no_traces(test_client, mock_jaeger_client):
    """Test getting metrics summary with no traces."""
    mock_jaeger_client.search_traces = AsyncMock(return_value={"data": []})
    
    response = test_client.get(
        "/api/metrics/summary?service=test-service&lookback=1h"
    )
    assert response.status_code == 200
    data = response.json()
    assert data["request_rate"] == 0
    assert data["error_rate"] == 0
    assert data["p95_latency_ms"] == 0

