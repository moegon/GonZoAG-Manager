# Model Sync Logic & Process Analysis

## Overview

The model sync process is a **recursive background task** that downloads and caches all parts catalog data for a specific equipment model from the John Deere API. It builds a complete tree structure of navigation nodes, diagrams, and parts in the local SQLite database.

## Architecture

### Data Model Hierarchy

```
EquipmentModel (1)
  └── NavigationNode (many, tree structure)
        └── Diagram (0 or 1 per node)
              └── Part (many, referenced by part_number)
```

### Status Tracking

The `EquipmentModel` table has a `sync_status` field with values:
- `"not_synced"` - Default, never synced
- `"syncing"` - Currently being synced
- `"synced"` - Successfully completed
- `"failed"` - Sync failed

## Sync Process Flow

### 1. Entry Point: `POST /api/v1/sync/model/{model_id}`

```python
@router.post("/sync/model/{model_id}")
async def sync_model(model_id: int, background_tasks: BackgroundTasks):
```

**Process:**
1. Validates model exists in database
2. Sets `sync_status = "syncing"` immediately
3. Commits status change
4. Queues background task: `sync_model_background(model_id)`
5. Returns immediately: `{"status": "sync_started", "model_id": model_id}`

**Key Point:** This is **asynchronous** - the API returns immediately while sync runs in background.

---

### 2. Background Task: `sync_model_background()`

```python
async def sync_model_background(model_id: int):
```

**Process Flow:**

```
1. Create HTTP client and database session
2. Fetch EquipmentModel from database
3. Set sync_status = "syncing"
4. Call sync_navigation_nodes_recursive() with:
   - model_id
   - parent_id = None (start at root)
   - sync_diagrams = True
5. After completion:
   - Count synced nodes and diagrams
   - Set sync_status = "synced"
   - Set last_synced = current timestamp
6. If error occurs:
   - Set sync_status = "failed"
   - Log error
```

---

### 3. Core Recursive Function: `sync_navigation_nodes_recursive()`

This is the **heart of the sync process** - it recursively traverses the navigation tree.

#### Function Signature

```python
async def sync_navigation_nodes_recursive(
    client: httpx.AsyncClient,
    session: Session,
    model_id: int,
    parent_id: Optional[int] = None,  # None = root level
    max_depth: int = 50,              # Safety limit
    current_depth: int = 0,
    sync_diagrams: bool = True,
) -> int  # Returns count of nodes synced
```

#### Algorithm

```
For each level of the tree:

1. SAFETY CHECK: If current_depth >= max_depth, return 0
   (Prevents infinite loops)

2. FETCH CHILDREN: Call fetch_navigation_children()
   - API: POST /api/v1/navigation/p/getChildren
   - Body: {"modelId": model_id, "parentId": parent_id}
   - Returns: List of child node data

3. PROCESS EACH CHILD:
   For each child_data in children_data:
   
   a. CHECK CACHE:
      - Look for existing NavigationNode with same:
        * model_id
        * parent_id
        * node_title
      - If exists: Update json_data
      - If not: Create new NavigationNode
   
   b. SAVE NODE:
      - Add to session
      - Flush to get node_id
   
   c. SYNC DIAGRAM (if sync_diagrams=True):
      - Call sync_diagrams_for_node(node_id)
      - If diagram exists:
        * Sync diagram data
        * Extract part numbers from diagram
        * Sync parts data
   
   d. RECURSE:
      - Call sync_navigation_nodes_recursive() with:
        * parent_id = current node_id
        * current_depth = current_depth + 1
   
   e. DELAY: await asyncio.sleep(0.1)
      (Prevents API rate limiting)

4. COMMIT: session.commit()
   (Commits all nodes at this level)

5. RETURN: Total count of nodes synced
```

#### Recursion Example

```
Level 0 (root, parent_id=None):
  ├─ "Engine" (node_id=1)
  ├─ "Transmission" (node_id=2)
  └─ "Hydraulics" (node_id=3)

Level 1 (parent_id=1, "Engine"):
  ├─ "Cylinder Head" (node_id=4, parent_id=1)
  ├─ "Crankshaft" (node_id=5, parent_id=1)
  └─ "Pistons" (node_id=6, parent_id=1)

Level 2 (parent_id=4, "Cylinder Head"):
  └─ "Valves" (node_id=7, parent_id=4)
```

---

### 4. Navigation Children Fetching: `fetch_navigation_children()`

```python
async def fetch_navigation_children(
    client: httpx.AsyncClient,
    model_id: int,
    parent_id: Optional[int] = None,
) -> List[Dict[str, Any]]
```

**Process:**
1. Build request body:
   ```json
   {
     "modelId": 123,
     "parentId": 456  // Optional
   }
   ```
2. POST to Deere API: `/api/v1/navigation/p/getChildren`
3. Returns list of child node objects with structure:
   ```json
   [
     {
       "id": 789,
       "title": "Engine Parts",
       "type": "category",
       // ... other fields
     }
   ]
   ```

**Error Handling:**
- Logs errors but re-raises them
- Parent function handles rollback

---

### 5. Diagram Syncing: `sync_diagrams_for_node()`

```python
async def sync_diagrams_for_node(
    client: httpx.AsyncClient,
    session: Session,
    node_id: int,
) -> Optional[int]  # Returns diagram_id or None
```

**Process:**
1. Check if diagram already exists for this node
2. Call `fetch_diagram_data(node_id)`:
   - POST to Deere API: `/api/v1/sidebyside/sidebysidePage`
   - Body: `{"nodeId": node_id}`
   - If 404: No diagram exists (return None)
   - If success: Returns diagram JSON data
3. Save diagram:
   - If exists: Update `json_data` and `diagram_name`
   - If not: Create new Diagram record
4. Flush to get diagram_id
5. Return diagram_id (or None if no diagram)

**Key Point:** Not all navigation nodes have diagrams. Some are just category folders.

---

### 6. Part Syncing: `sync_parts_for_diagram()`

```python
async def sync_parts_for_diagram(
    client: httpx.AsyncClient,
    session: Session,
    diagram: Diagram,
) -> int  # Returns count of parts synced
```

**Process:**

```
1. EXTRACT PART NUMBERS:
   - Call extract_part_numbers(diagram.json_data)
   - Handles multiple data structures:
     * parts[] with partNumber
     * items[] with partNumber
     * parts[] with part_number
     * parts[] as simple strings
   - Returns unique list of part numbers

2. BATCH FETCH PARTS:
   - Split into batches of 50 (API limit protection)
   - For each batch:
     a. POST to Deere API: /api/v1/integration/parts
     b. Body: {"partNumbers": ["ABC123", "DEF456", ...]}
     c. Returns list of part data:
        [
          {
            "partNumber": "ABC123",
            "name": "Gasket",
            "priceInfo": {...}
          }
        ]
     d. For each part:
        * Check if Part exists by part_number
        * If exists: Update price_info and last_price_check
        * If not: Create new Part record
     e. Small delay: await asyncio.sleep(0.2)
     f. Continue to next batch

3. RETURN: Total count of parts processed
```

**Important Notes:**
- Parts are **global** (not model-specific)
- Same part number can appear in multiple diagrams
- Parts table is **upserted** (update if exists, insert if not)
- Price data is volatile, so it's always refreshed

---

### 7. Part Number Extraction: `extract_part_numbers()`

```python
def extract_part_numbers(diagram_data: Dict[str, Any]) -> List[str]
```

**Logic:**
- Handles multiple possible JSON structures from Deere API
- Looks for `parts[]` or `items[]` arrays
- Extracts part numbers from:
  - `part.partNumber`
  - `part.part_number`
  - `part.number`
  - Direct string values
- Returns unique list (using set internally)

---

## Timing & Rate Limiting

The sync process includes **deliberate delays** to prevent overwhelming the Deere API:

1. **After each node processed:** `await asyncio.sleep(0.1)` (100ms)
2. **After diagram/parts sync:** `await asyncio.sleep(0.1)` (100ms)
3. **Between part batches:** `await asyncio.sleep(0.2)` (200ms)

**Example timing for a model:**
- 100 nodes × 0.1s = 10 seconds minimum
- 50 diagrams × 0.1s = 5 seconds
- 1000 parts in 20 batches × 0.2s = 4 seconds
- **Total overhead: ~19 seconds** (plus actual API call time)

For a large model with 500+ nodes, this can take **10-30 minutes**.

---

## Error Handling Strategy

### Levels of Error Handling

1. **API Call Errors:**
   - `fetch_navigation_children()` - Re-raises (causes rollback)
   - `fetch_diagram_data()` - Returns None for 404, re-raises others
   - `sync_parts_for_diagram()` - Logs and continues with next batch

2. **Database Errors:**
   - `sync_navigation_nodes_recursive()` - Rollback on error
   - `sync_model_background()` - Sets status to "failed" on any exception

3. **Graceful Degradation:**
   - Diagram sync failure doesn't stop node sync
   - Part batch failure doesn't stop other batches
   - Node-level errors are logged but don't stop recursion

### Rollback Strategy

- **Per-level commits:** Each level of recursion commits after processing all children
- **Partial sync possible:** If sync fails at level 3, levels 0-2 are already saved
- **Status tracking:** Model status always reflects current state

---

## Database Transaction Strategy

### Transaction Boundaries

1. **Per Recursion Level:**
   - All nodes at a level are committed together
   - If error occurs, that level is rolled back
   - Previous levels remain committed

2. **Diagram/Part Sync:**
   - Each diagram sync is independent
   - Parts are committed in batches
   - Failures don't rollback nodes

3. **Status Updates:**
   - Status changes are committed immediately
   - Allows UI to see progress

### Why This Strategy?

- **Resilience:** Partial syncs are better than nothing
- **Performance:** Smaller transactions = less locking
- **Observability:** Status updates visible immediately

---

## Status Endpoint: `GET /api/v1/sync/model/{model_id}/status`

```python
@router.get("/sync/model/{model_id}/status")
async def get_sync_status(model_id: int):
```

**Returns:**
```json
{
  "model_id": 123,
  "model_name": "S680",
  "sync_status": "syncing",  // or "synced", "failed", "not_synced"
  "last_synced": "2024-01-15T10:30:00Z",  // or null
  "stats": {
    "nodes_count": 456,
    "diagrams_count": 234
  }
}
```

**Use Case:** Admin UI can poll this endpoint to show sync progress.

---

## Potential Issues & Improvements

### Current Limitations

1. **No Real-time Progress:**
   - Can't see "processing node X of Y"
   - Only final count available

2. **No Partial Resume:**
   - Failed syncs restart from beginning
   - Could optimize by checking existing nodes

3. **No Concurrency Control:**
   - Multiple syncs for same model could conflict
   - Should check status before starting

4. **Memory Usage:**
   - Large models with deep trees could use significant memory
   - Recursion depth limit helps but may not be enough

### Suggested Improvements

1. **Add Progress Tracking:**
   ```python
   # Add to EquipmentModel
   sync_progress: Optional[dict] = Field(default=None)
   # {"nodes_processed": 100, "nodes_total": 500, "current_node": "Engine"}
   ```

2. **Add Incremental Sync:**
   - Check `last_synced` timestamp
   - Only sync nodes modified since last sync

3. **Add Concurrency Lock:**
   ```python
   if model.sync_status == "syncing":
       raise HTTPException(409, "Sync already in progress")
   ```

4. **Add Batch Processing:**
   - Process nodes in batches instead of all at once
   - Better memory management for large models

---

## Example Sync Timeline

For a model with 100 nodes, 50 diagrams, 500 parts:

```
T+0s:     POST /sync/model/123 → Returns immediately
T+0.1s:   Background task starts
T+0.2s:   Status = "syncing"
T+1s:     Level 0: 10 root nodes fetched
T+2s:     Level 0: 10 root nodes saved
T+3s:     Level 0: 5 diagrams synced
T+5s:     Level 1: 30 nodes fetched (children of root)
T+8s:     Level 1: 30 nodes saved
T+10s:    Level 1: 15 diagrams synced
T+15s:    Level 2: 60 nodes fetched
...
T+300s:   All levels complete
T+301s:   Status = "synced", last_synced = now
```

---

## Testing the Sync

### Manual Test

1. **Start Backend:**
   ```bash
   cd backend
   opentelemetry-instrument uvicorn main:app --reload
   ```

2. **Trigger Sync:**
   ```bash
   curl -X POST http://localhost:8000/api/v1/sync/model/1
   ```

3. **Check Status:**
   ```bash
   curl http://localhost:8000/api/v1/sync/model/1/status
   ```

4. **Monitor Logs:**
   - Watch for sync progress logs
   - Check for any errors

### Expected Behavior

- Returns `{"status": "sync_started"}` immediately
- Status endpoint shows `"syncing"` then `"synced"`
- Database tables populate with data
- Logs show node/diagram/part counts

---

## Summary

The model sync is a **sophisticated recursive process** that:

1. ✅ Traverses navigation tree recursively
2. ✅ Syncs diagrams for each node
3. ✅ Extracts and syncs parts from diagrams
4. ✅ Handles errors gracefully
5. ✅ Tracks sync status
6. ✅ Prevents API rate limiting with delays
7. ✅ Uses database transactions efficiently

**Key Strengths:**
- Resilient error handling
- Efficient use of transactions
- Handles edge cases (missing diagrams, 404s, etc.)
- Prevents infinite recursion

**Areas for Enhancement:**
- Real-time progress tracking
- Incremental sync support
- Concurrency control
- Better memory management for very large models

