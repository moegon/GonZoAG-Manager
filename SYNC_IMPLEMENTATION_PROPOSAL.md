# Model Sync Implementation - Detailed Proposal

## Overview
This document outlines the detailed implementation plan for completing the Model Sync feature in `backend/routers/sync.py`. The sync process will recursively fetch all navigation nodes, diagrams, and parts for a given equipment model.

---

## Task Breakdown

### Task 1: Add Sync Status Field to EquipmentModel
**Status:** Not Started  
**Priority:** High (Required for tracking)

#### Subtasks:
1. **Update `models.py`**
   - Add `sync_status` field to `EquipmentModel` model
   - Type: `Optional[str]` with values: `"not_synced"`, `"syncing"`, `"synced"`, `"failed"`
   - Default: `"not_synced"`
   - Add index for efficient querying

2. **Create Database Migration**
   - Add Alembic migration (or manual SQL) to add `sync_status` column
   - Set default value for existing records to `"not_synced"`

3. **Update Model Sync Endpoint**
   - Set `sync_status = "syncing"` when sync starts
   - Set `sync_status = "synced"` on successful completion
   - Set `sync_status = "failed"` on error

---

### Task 2: Implement Recursive Navigation Node Fetching
**Status:** Not Started  
**Priority:** High (Core functionality)

#### Subtasks:
1. **Create Helper Function: `fetch_navigation_children()`**
   - Accepts: `client` (httpx.AsyncClient), `session` (Session), `model_id` (int), `parent_id` (Optional[int])
   - Queries Deere API: `POST /api/v1/navigation/p/getChildren`
   - Request body: `{"modelId": model_id, "parentId": parent_id}`
   - Returns: List of navigation node data from API

2. **Create Recursive Function: `sync_navigation_nodes_recursive()`**
   - Accepts: `client`, `session`, `model_id`, `parent_id` (None for root)
   - Fetches children for current parent
   - For each child node:
     - Check if already exists in DB (by model_id + parent_id + node_title)
     - If not exists, create `NavigationNode` record
     - Recursively call `sync_navigation_nodes_recursive()` for each child
   - Returns: Count of nodes synced

3. **Handle Edge Cases**
   - Prevent infinite loops (max depth limit? or check for cycles)
   - Handle duplicate nodes gracefully
   - Skip nodes that are already cached (optional optimization)

---

### Task 3: Implement Diagram Fetching for Each Node
**Status:** Not Started  
**Priority:** High (Core functionality)

#### Subtasks:
1. **Create Helper Function: `fetch_diagram_data()`**
   - Accepts: `client`, `session`, `node_id` (int)
   - Queries Deere API: `POST /api/v1/sidebyside/sidebysidePage`
   - Request body: `{"nodeId": node_id}`
   - Returns: Diagram data from API (includes parts list)

2. **Create Function: `sync_diagrams_for_node()`**
   - Accepts: `client`, `session`, `node_id`
   - Calls `fetch_diagram_data()` for the node
   - If diagram data exists:
     - Check if `Diagram` record exists for this `node_id`
     - If not exists, create `Diagram` record with:
       - `node_id`: the navigation node ID
       - `diagram_name`: from API response
       - `json_data`: full API response (contains parts list)
       - `image_base64`: initially None (will be fetched separately)
   - Returns: Diagram ID or None

3. **Integrate with Navigation Sync**
   - After syncing each navigation node, call `sync_diagrams_for_node()`
   - Handle cases where a node has no diagrams gracefully

---

### Task 4: Implement Parts Fetching for Each Diagram
**Status:** Not Started  
**Priority:** High (Core functionality)

#### Subtasks:
1. **Extract Part Numbers from Diagram Data**
   - Parse `diagram.json_data` to extract part numbers
   - API response structure may vary - need to identify the correct field
   - Common patterns: `parts[]`, `partNumbers[]`, `items[].partNumber`

2. **Create Function: `sync_parts_for_diagram()`**
   - Accepts: `client`, `session`, `diagram` (Diagram object)
   - Extracts part numbers from `diagram.json_data`
   - If part numbers exist:
     - Query Deere API: `POST /api/v1/integration/parts`
     - Request body: `{"partNumbers": [list of part numbers]}`
     - For each part in response:
       - Check if `Part` record exists (by `part_number`)
       - If exists, update `price_info` and `last_price_check`
       - If not exists, create new `Part` record
   - Returns: Count of parts synced

3. **Integrate with Diagram Sync**
   - After syncing each diagram, call `sync_parts_for_diagram()`
   - Handle cases where diagram has no parts gracefully

---

### Task 5: Add Sync Status Tracking Throughout Process
**Status:** Not Started  
**Priority:** Medium (User experience)

#### Subtasks:
1. **Update Status at Key Milestones**
   - When sync starts: `sync_status = "syncing"`
   - During sync: Could add progress tracking (optional enhancement)
   - On completion: `sync_status = "synced"`, update `last_synced = datetime.utcnow()`
   - On failure: `sync_status = "failed"`

2. **Add Status Check Endpoint** (Optional but Recommended)
   - `GET /api/v1/sync/model/{model_id}/status`
   - Returns current sync status and progress info
   - Enables Admin UI to poll for status updates

3. **Update Sync Response**
   - Modify `POST /api/v1/sync/model/{model_id}` to return sync status immediately
   - Include estimated completion time or progress percentage (if tracked)

---

### Task 6: Add Error Handling and Retry Logic
**Status:** Not Started  
**Priority:** High (Reliability)

#### Subtasks:
1. **Implement Retry Decorator/Helper**
   - Create `retry_async()` function with exponential backoff
   - Parameters: max_retries (default 3), backoff_factor (default 2), timeout
   - Handle specific exception types: `httpx.HTTPError`, `httpx.TimeoutException`

2. **Add Error Handling to Each Fetch Operation**
   - Wrap API calls in try-except blocks
   - Log errors with context (model_id, node_id, diagram_id, etc.)
   - Continue sync for other nodes/diagrams even if one fails
   - Collect errors and report at end

3. **Add Transaction Management**
   - Use database transactions for atomicity
   - Rollback on critical errors (optional - may want partial sync)
   - Commit after each successful node/diagram sync (allows partial progress)

4. **Add Error Logging**
   - Use Python `logging` module
   - Log sync start, progress milestones, errors, and completion
   - Include trace IDs if OpenTelemetry is configured

5. **Handle Rate Limiting**
   - Add delays between API calls (e.g., 0.1-0.5 seconds)
   - Respect `Retry-After` headers if API returns 429
   - Implement request queuing for large syncs

---

### Task 7: Implement Image Fetching (Optional Enhancement)
**Status:** Not Started  
**Priority:** Low (Nice to have)

#### Subtasks:
1. **Extract Image IDs from Diagram Data**
   - Parse `diagram.json_data` to find image IDs (`iid` field)

2. **Create Function: `sync_image_for_diagram()`**
   - Accepts: `client`, `session`, `diagram_id`, `iid`
   - Query Deere API: `POST /api/v1/image/getImage`
   - Request body: `{"iid": iid, "diagramId": diagram_id}`
   - Update `Diagram.image_base64` with response

3. **Integrate with Diagram Sync**
   - After syncing diagram, call `sync_image_for_diagram()` if image ID exists
   - This is optional as images are large and can be fetched on-demand

---

## Implementation Order

### Phase 1: Foundation (Tasks 1, 2)
1. Add sync_status field to EquipmentModel
2. Implement basic recursive navigation node fetching
3. Test with a single model

### Phase 2: Core Functionality (Tasks 3, 4)
4. Implement diagram fetching
5. Implement parts fetching
6. Test end-to-end sync for a small model

### Phase 3: Reliability (Task 6)
7. Add error handling and retry logic
8. Add transaction management
9. Add logging

### Phase 4: User Experience (Task 5)
10. Add status tracking and status endpoint
11. Test with Admin UI integration

### Phase 5: Optimization (Task 7, Optional)
12. Add image fetching (if needed)
13. Add progress tracking
14. Add sync cancellation support

---

## Technical Considerations

### API Request Structure
Based on existing routers, the Deere API expects:
- Navigation: `POST /api/v1/navigation/p/getChildren` with `{"modelId": int, "parentId": int | null}`
- Diagrams: `POST /api/v1/sidebyside/sidebysidePage` with `{"nodeId": int}`
- Parts: `POST /api/v1/integration/parts` with `{"partNumbers": [str]}`
- Images: `POST /api/v1/image/getImage` with `{"iid": str, "diagramId": int}`

### Database Considerations
- Use session management carefully (create new session in background task)
- Consider using `session.commit()` after batches to avoid long transactions
- Add indexes if needed for performance

### Performance Considerations
- Large models may have thousands of nodes/diagrams/parts
- Consider batch processing for parts API calls
- Add rate limiting to avoid overwhelming the Deere API
- Consider async/await for concurrent requests (within limits)

### Error Recovery
- Track which nodes/diagrams were successfully synced
- Allow re-sync to skip already-synced items (optional)
- Store error details for debugging

---

## Testing Strategy

1. **Unit Tests**
   - Test recursive navigation node fetching
   - Test diagram fetching logic
   - Test parts extraction and fetching
   - Test error handling and retries

2. **Integration Tests**
   - Test full sync flow with mock Deere API
   - Test error scenarios (API failures, timeouts)
   - Test database state after sync

3. **Manual Testing**
   - Sync a small model (few nodes)
   - Sync a medium model (10-20 nodes)
   - Monitor sync status updates
   - Verify all data is cached correctly

---

## Next Steps

1. Review and approve this proposal
2. Start with Phase 1 (Tasks 1-2)
3. Iterate through each phase
4. Test after each phase
5. Update REMAINING_TASKS.md as tasks are completed

