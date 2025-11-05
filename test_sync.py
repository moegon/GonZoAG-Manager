#!/usr/bin/env python3
"""
Test script to sync a model and monitor progress.

Usage:
    python test_sync.py [model_id]
    python test_sync.py --list           # List all models
    python test_sync.py --search "S680"  # Search for models
"""

import sys
import time
import argparse
from typing import Optional, Dict, Any
from datetime import datetime

try:
    import requests
except ImportError:
    print("ERROR: requests library not found. Install with: pip install requests")
    print("Or: pip install -r test_requirements.txt")
    sys.exit(1)


API_BASE_URL = "http://localhost:8000"


def print_status(message: str, status: str = "INFO"):
    """Print colored status message."""
    colors = {
        "INFO": "\033[0;34m",    # Blue
        "SUCCESS": "\033[0;32m", # Green
        "ERROR": "\033[0;31m",   # Red
        "WARN": "\033[1;33m",    # Yellow
        "PROGRESS": "\033[0;36m", # Cyan
    }
    reset = "\033[0m"
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"{colors.get(status, '')}[{timestamp}] {message}{reset}")


def list_models() -> list:
    """List all models in the database."""
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/db/models", params={"limit": 100})
        response.raise_for_status()
        data = response.json()
        return data.get("items", [])
    except requests.exceptions.RequestException as e:
        print_status(f"Failed to list models: {e}", "ERROR")
        return []


def search_models(query: str) -> list:
    """Search for models."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/v1/search/model",
            params={"q": query}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print_status(f"Failed to search models: {e}", "ERROR")
        return []


def get_sync_status(model_id: int) -> Optional[Dict[str, Any]]:
    """Get sync status for a model."""
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/sync/model/{model_id}/status")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print_status(f"Failed to get status: {e}", "ERROR")
        return None


def start_sync(model_id: int) -> bool:
    """Start sync for a model."""
    try:
        response = requests.post(f"{API_BASE_URL}/api/v1/sync/model/{model_id}")
        
        if response.status_code == 409:
            print_status(f"Sync already in progress for model {model_id}", "WARN")
            return False
        elif response.status_code == 404:
            print_status(f"Model {model_id} not found", "ERROR")
            return False
        
        response.raise_for_status()
        data = response.json()
        print_status(f"Sync started: {data.get('status')}", "SUCCESS")
        return True
    except requests.exceptions.RequestException as e:
        print_status(f"Failed to start sync: {e}", "ERROR")
        return False


def format_progress(progress: Optional[Dict[str, Any]]) -> str:
    """Format progress information for display."""
    if not progress:
        return "No progress data"
    
    nodes_processed = progress.get("nodes_processed", 0)
    nodes_total = progress.get("nodes_total", 0)
    current_node = progress.get("current_node", "Unknown")
    level = progress.get("level", 0)
    
    if nodes_total > 0:
        percentage = (nodes_processed / nodes_total) * 100
        progress_bar = "█" * int(percentage / 2) + "░" * (50 - int(percentage / 2))
        return f"[{progress_bar}] {nodes_processed}/{nodes_total} nodes ({percentage:.1f}%) - {current_node} (Level {level})"
    else:
        return f"{nodes_processed} nodes processed - {current_node} (Level {level})"


def monitor_sync(model_id: int, model_name: str = "Unknown", poll_interval: int = 2):
    """Monitor sync progress until completion."""
    print_status(f"Monitoring sync for model {model_id} ({model_name})", "INFO")
    print_status("Press Ctrl+C to stop monitoring (sync will continue in background)", "WARN")
    print()
    
    last_status = None
    start_time = time.time()
    
    try:
        while True:
            status = get_sync_status(model_id)
            if not status:
                time.sleep(poll_interval)
                continue
            
            sync_status = status.get("sync_status")
            progress = status.get("sync_progress")
            stats = status.get("stats", {})
            
            # Only print if status changed or progress updated
            if status != last_status:
                # Clear line and print status
                print("\r" + " " * 100 + "\r", end="")  # Clear line
                
                if sync_status == "syncing":
                    progress_text = format_progress(progress)
                    elapsed = int(time.time() - start_time)
                    print(f"\r[PROGRESS] Status: {sync_status.upper()} | {progress_text} | Elapsed: {elapsed}s", end="", flush=True)
                elif sync_status == "synced":
                    print()  # New line
                    print_status(f"✓ Sync completed successfully!", "SUCCESS")
                    print_status(f"  Nodes: {stats.get('nodes_count', 0)}", "INFO")
                    print_status(f"  Diagrams: {stats.get('diagrams_count', 0)}", "INFO")
                    if status.get("last_synced"):
                        print_status(f"  Completed at: {status['last_synced']}", "INFO")
                    break
                elif sync_status == "failed":
                    print()  # New line
                    print_status("✗ Sync failed", "ERROR")
                    break
                elif sync_status == "not_synced":
                    print()  # New line
                    print_status("Sync not started", "WARN")
                    break
                
                last_status = status
            
            time.sleep(poll_interval)
            
    except KeyboardInterrupt:
        print()  # New line
        print_status("Monitoring stopped. Sync continues in background.", "WARN")
        print_status(f"Check status with: python test_sync.py {model_id}", "INFO")


def main():
    parser = argparse.ArgumentParser(description="Test model sync functionality")
    parser.add_argument("model_id", type=int, nargs="?", help="Model ID to sync")
    parser.add_argument("--list", action="store_true", help="List all models")
    parser.add_argument("--search", type=str, help="Search for models")
    parser.add_argument("--no-monitor", action="store_true", help="Start sync but don't monitor")
    parser.add_argument("--poll-interval", type=int, default=2, help="Polling interval in seconds (default: 2)")
    
    args = parser.parse_args()
    
    # Check if backend is running
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        response.raise_for_status()
    except requests.exceptions.RequestException:
        print_status("Backend API is not running. Start it with: ./launch.sh", "ERROR")
        sys.exit(1)
    
    # List models
    if args.list:
        print_status("Fetching models...", "INFO")
        models = list_models()
        if not models:
            print_status("No models found in database", "WARN")
            print_status("Search for models first using: python test_sync.py --search 'query'", "INFO")
        else:
            print_status(f"Found {len(models)} models:", "SUCCESS")
            print()
            print(f"{'ID':<8} {'Model Name':<30} {'Status':<15} {'Last Synced':<20}")
            print("-" * 80)
            for model in models:
                model_id = model.get("id", "N/A")
                model_name = model.get("model_name", "Unknown")[:28]
                sync_status = model.get("sync_status", "unknown")
                last_synced = model.get("last_synced", "Never")
                if last_synced and last_synced != "Never":
                    try:
                        dt = datetime.fromisoformat(last_synced.replace("Z", "+00:00"))
                        last_synced = dt.strftime("%Y-%m-%d %H:%M")
                    except:
                        pass
                print(f"{model_id:<8} {model_name:<30} {sync_status:<15} {last_synced:<20}")
        return
    
    # Search models
    if args.search:
        print_status(f"Searching for models matching '{args.search}'...", "INFO")
        models = search_models(args.search)
        if not models:
            print_status("No models found", "WARN")
        else:
            print_status(f"Found {len(models)} models:", "SUCCESS")
            print()
            print(f"{'ID':<8} {'Model Name':<30}")
            print("-" * 40)
            for model in models:
                model_id = model.get("id", "N/A")
                model_name = model.get("name", model.get("model_name", "Unknown"))[:28]
                print(f"{model_id:<8} {model_name:<30}")
        return
    
    # Sync model
    if not args.model_id:
        print_status("Please provide a model ID, or use --list to see available models", "ERROR")
        print_status("Usage: python test_sync.py <model_id>", "INFO")
        print_status("       python test_sync.py --list", "INFO")
        print_status("       python test_sync.py --search 'query'", "INFO")
        sys.exit(1)
    
    model_id = args.model_id
    
    # Get model info
    status = get_sync_status(model_id)
    if not status:
        print_status(f"Model {model_id} not found", "ERROR")
        sys.exit(1)
    
    model_name = status.get("model_name", "Unknown")
    current_status = status.get("sync_status")
    
    print_status(f"Model: {model_name} (ID: {model_id})", "INFO")
    print_status(f"Current Status: {current_status}", "INFO")
    print()
    
    # Check if already syncing
    if current_status == "syncing":
        print_status("Model is already syncing", "WARN")
        if not args.no_monitor:
            monitor_sync(model_id, model_name, args.poll_interval)
        return
    
    # Start sync
    print_status("Starting sync...", "INFO")
    if not start_sync(model_id):
        sys.exit(1)
    
    # Monitor if requested
    if not args.no_monitor:
        time.sleep(1)  # Wait a moment for sync to start
        monitor_sync(model_id, model_name, args.poll_interval)
    else:
        print_status("Sync started. Monitor with: python test_sync.py {model_id}", "INFO")


if __name__ == "__main__":
    main()

