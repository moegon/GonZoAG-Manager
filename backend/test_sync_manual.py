#!/usr/bin/env python3
"""Manual test script for Phase 2 sync functionality."""
import asyncio
import httpx
import time

BACKEND_URL = "http://localhost:8000"


async def test_sync():
    """Test the sync functionality."""
    async with httpx.AsyncClient() as client:
        print("=" * 60)
        print("Phase 2 Sync Test")
        print("=" * 60)
        
        # Step 1: Search for a model
        print("\n1. Searching for a model...")
        try:
            search_response = await client.get(
                f"{BACKEND_URL}/api/v1/search/model",
                params={"q": "s680"}
            )
            search_response.raise_for_status()
            models = search_response.json()
            
            if not models:
                print("   ❌ No models found. Please ensure the backend is running and the Deere API is accessible.")
                return
            
            model = models[0]
            model_id = model.get("id")
            model_name = model.get("name", "Unknown")
            print(f"   ✓ Found model: {model_name} (ID: {model_id})")
            
            # If model is from search API, we need to get its database ID
            # The search API returns models from Deere, which might not have a DB ID
            # Let's check if we can get models from the database
            db_models_response = await client.get(f"{BACKEND_URL}/api/v1/db/models?limit=10")
            if db_models_response.status_code == 200:
                db_models = db_models_response.json().get("items", [])
                if db_models:
                    model_id = db_models[0]["id"]
                    model_name = db_models[0]["model_name"]
                    print(f"   ✓ Using model from database: {model_name} (ID: {model_id})")
                else:
                    print("   ⚠ No models in database. You may need to search first to create a model.")
                    print("   Creating model entry from search result...")
                    # The model should be created automatically by the search endpoint
                    # Let's try to use the first model from search
                    if not model_id:
                        print("   ❌ Cannot determine model ID. Aborting test.")
                        return
        except Exception as e:
            print(f"   ❌ Error searching for model: {e}")
            return
        
        # Step 2: Check initial sync status
        print(f"\n2. Checking initial sync status for model {model_id}...")
        try:
            status_response = await client.get(
                f"{BACKEND_URL}/api/v1/sync/model/{model_id}/status"
            )
            if status_response.status_code == 200:
                status = status_response.json()
                print(f"   ✓ Current status: {status.get('sync_status')}")
                print(f"   ✓ Nodes: {status.get('stats', {}).get('nodes_count', 0)}")
                print(f"   ✓ Diagrams: {status.get('stats', {}).get('diagrams_count', 0)}")
            else:
                print(f"   ⚠ Status endpoint returned {status_response.status_code}")
        except Exception as e:
            print(f"   ⚠ Could not get status (model may not exist in DB): {e}")
        
        # Step 3: Start sync
        print(f"\n3. Starting sync for model {model_id}...")
        try:
            sync_response = await client.post(
                f"{BACKEND_URL}/api/v1/sync/model/{model_id}"
            )
            sync_response.raise_for_status()
            result = sync_response.json()
            print(f"   ✓ Sync started: {result}")
        except Exception as e:
            print(f"   ❌ Error starting sync: {e}")
            return
        
        # Step 4: Poll for sync status
        print("\n4. Monitoring sync progress...")
        max_wait = 60  # Maximum seconds to wait
        start_time = time.time()
        last_status = None
        
        while time.time() - start_time < max_wait:
            try:
                status_response = await client.get(
                    f"{BACKEND_URL}/api/v1/sync/model/{model_id}/status"
                )
                if status_response.status_code == 200:
                    status = status_response.json()
                    current_status = status.get('sync_status')
                    nodes_count = status.get('stats', {}).get('nodes_count', 0)
                    diagrams_count = status.get('stats', {}).get('diagrams_count', 0)
                    
                    # Only print if status changed
                    if current_status != last_status:
                        print(f"   Status: {current_status} | Nodes: {nodes_count} | Diagrams: {diagrams_count}")
                        last_status = current_status
                    
                    if current_status == "synced":
                        print("\n   ✓ Sync completed successfully!")
                        print(f"   Final stats:")
                        print(f"     - Nodes: {nodes_count}")
                        print(f"     - Diagrams: {diagrams_count}")
                        break
                    elif current_status == "failed":
                        print("\n   ❌ Sync failed!")
                        break
                    
                    await asyncio.sleep(2)  # Check every 2 seconds
                else:
                    print(f"   ⚠ Status check returned {status_response.status_code}")
                    break
            except Exception as e:
                print(f"   ⚠ Error checking status: {e}")
                break
        
        if time.time() - start_time >= max_wait:
            print("\n   ⚠ Sync is taking longer than expected. Check logs for details.")
        
        # Step 5: Verify data in database
        print("\n5. Verifying synced data...")
        try:
            # Check nodes
            nodes_response = await client.get(f"{BACKEND_URL}/api/v1/db/nodes?limit=10")
            if nodes_response.status_code == 200:
                nodes_data = nodes_response.json()
                nodes = nodes_data.get("items", [])
                print(f"   ✓ Found {len(nodes)} nodes in database")
                if nodes:
                    print(f"   Sample node: {nodes[0].get('node_title', 'N/A')}")
            
            # Check diagrams
            diagrams_response = await client.get(f"{BACKEND_URL}/api/v1/db/diagrams?limit=10")
            if diagrams_response.status_code == 200:
                diagrams_data = diagrams_response.json()
                diagrams = diagrams_data.get("items", [])
                print(f"   ✓ Found {len(diagrams)} diagrams in database")
                if diagrams:
                    print(f"   Sample diagram: {diagrams[0].get('diagram_name', 'N/A')}")
            
            # Check parts
            parts_response = await client.get(f"{BACKEND_URL}/api/v1/db/parts?limit=10")
            if parts_response.status_code == 200:
                parts_data = parts_response.json()
                parts = parts_data.get("items", [])
                print(f"   ✓ Found {len(parts)} parts in database")
                if parts:
                    print(f"   Sample part: {parts[0].get('part_number', 'N/A')}")
        except Exception as e:
            print(f"   ⚠ Error verifying data: {e}")
        
        print("\n" + "=" * 60)
        print("Test completed!")
        print("=" * 60)


if __name__ == "__main__":
    print("\n⚠ Note: Make sure the backend server is running on http://localhost:8000")
    print("   Start it with: cd backend && opentelemetry-instrument uvicorn main:app --reload\n")
    asyncio.run(test_sync())
