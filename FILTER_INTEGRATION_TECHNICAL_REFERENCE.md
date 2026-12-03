# React Filter Integration — Technical Reference

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     React App (App.tsx)                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ State:                                                   │ │
│  │  - allDevices (all 27 devices from DB)                 │ │
│  │  - filteredDevices (devices matching filters)          │ │
│  │  - searchQuery, statusFilter, typeFilter              │ │
│  │  - summary (calculated from allDevices)                │ │
│  └────────────────────────────────────────────────────────┘ │
│           ↓ Passes filters as props                          │
│  ┌────────────────────────────────────────────────────────┐ │
│  │          DeviceFilters Component                        │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │ │
│  │  │   Search     │  │   Status     │  │ Device Type  │ │ │
│  │  │   Input      │  │   Dropdown   │  │  Dropdown    │ │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │ │
│  │  ┌────────────────────────────────────────────────────┐ │ │
│  │  │         Clear Filters Button (conditional)          │ │ │
│  │  └────────────────────────────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────┘ │
│           ↓ Calls handlers (onChange events)                │
│  ┌────────────────────────────────────────────────────────┐ │
│  │        Handlers in App.tsx                             │ │
│  │  - handleSearch(query)                                 │ │
│  │  - handleStatusChange(status)                          │ │
│  │  - handleTypeChange(type)                              │ │
│  │  - handleClearFilters()                                │ │
│  └────────────────────────────────────────────────────────┘ │
│           ↓ Each handler updates state & calls               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │        fetchDevices(search, status, type)              │ │
│  │  (Fetches from backend with current filters)           │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
           ↓ Makes HTTP GET request to backend
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                            │
│  GET /devices?search=...&status=...&device_type=...        │
│  ✓ Filters by search term (name or ID)                     │
│  ✓ Filters by status (online/offline)                      │
│  ✓ Filters by device_type (router/switch/server)           │
│  ✓ Returns matching JSON array                             │
└─────────────────────────────────────────────────────────────┘
           ↓ Returns JSON array of devices
┌─────────────────────────────────────────────────────────────┐
│                   React App Rendering                        │
│  - Summary cards: Total/Online/Offline (from allDevices)   │
│  - Device table: Shows filteredDevices rows                │
│  - Empty states: "No matches" or "Register first"          │
└─────────────────────────────────────────────────────────────┘
```

---

## File Structure

### 1. `frontend/src/App.tsx` (Updated)

**Key Changes:**
- Added `DeviceFilters` import
- Split devices state: `allDevices` (full DB) and `filteredDevices` (filtered)
- Added filter state: `searchQuery`, `statusFilter`, `typeFilter`
- Modified `fetchDevices()` to accept filter parameters
- Added handler functions for each filter type

**Handler Flow:**
```typescript
handleSearch(query: string) {
  setSearchQuery(query);
  fetchDevices(query, statusFilter, typeFilter);
}
```

**Key Insight:** Summary cards use `allDevices`, not `filteredDevices`, to show true database counts.

---

### 2. `frontend/src/DeviceFilters.tsx` (New)

**Component Props:**
```typescript
interface DeviceFiltersProps {
  onSearch: (search: string) => void;
  onStatusChange: (status: string | null) => void;
  onTypeChange: (type: DeviceType | null) => void;
  onClearFilters: () => void;
  currentSearch: string;
  currentStatus: string | null;
  currentType: DeviceType | null;
}
```

**Key Features:**
- Controlled input fields (values from parent props)
- onChange handlers call parent functions immediately
- Clear Filters button shows only when `isFiltered` is true
- Proper handling of empty string vs null values

**Important:** Empty string in select dropdowns gets converted to `null` in handlers.

---

### 3. `frontend/src/DeviceFilters.css` (New)

**Responsive Grid Breakpoints:**

| Breakpoint | Layout | Columns |
|-----------|--------|---------|
| > 1200px | 4-column grid | Search (2 cols) + Status + Type + Actions (1 col) |
| 768px - 1200px | 3-column grid | Search (1 col full width) + Status + Type + Actions (1 row) |
| 480px - 768px | 2-column grid | Search (2 cols full width) + Status + Type |
| < 480px | 1-column | All elements full width stacked |

**Styling:**
- Input/select focus: `border-color: #0066cc` with shadow
- Hover: Subtle background color shift
- Transitions: Smooth 0.2s ease for interactions
- Clear button: Gradient on hover, appears only when active

---

### 4. `frontend/src/api.ts` (Updated)

**Old Method:**
```typescript
async getDevices(): Promise<Device[]>
```

**New Method:**
```typescript
async getDevices(
  search?: string,
  status?: string | null,
  device_type?: DeviceType | null
): Promise<Device[]>
```

**URL Building Logic:**
```typescript
const params = new URLSearchParams();
if (search && search.trim()) params.append('search', search.trim());
if (status) params.append('status', status);
if (device_type) params.append('device_type', device_type);
const queryString = params.toString();
const url = queryString.length > 0 
  ? `${API_BASE_URL}devices?${queryString}`
  : `${API_BASE_URL}devices`;
```

**Result Examples:**
- No filters: `/devices`
- Search only: `/devices?search=Router`
- Status only: `/devices?status=online`
- Combined: `/devices?search=Router&status=online&device_type=router`

---

## Data Flow Example

### Scenario: User searches for "Router" and filters by status=online

1. **User Action**: Types "Router" in search input
2. **Event**: `onChange` fired on search input
3. **Handler Called**: `handleSearch("Router")`
4. **State Update**: `setSearchQuery("Router")`
5. **API Call**: `fetchDevices("Router", null, null)`
6. **HTTP Request**: `GET /devices?search=Router`
7. **Backend Response**: 
   ```json
   [
     {"device_id": "RTR-001", "name": "Core Router", "status": "online"},
     {"device_id": "RTR-002", "name": "Edge Router", "status": "online"},
     {"device_id": "RTR-003", "name": "Remote Router", "status": "offline"},
     // ... more routers
   ]
   ```
8. **State Update**: `setFilteredDevices([...])`
9. **Re-render**: Table shows all "Router" devices

10. **User Action**: Selects "Online" from status dropdown
11. **Handler Called**: `handleStatusChange("online")`
12. **State Update**: `setStatusFilter("online")`
13. **API Call**: `fetchDevices("Router", "online", null)`
14. **HTTP Request**: `GET /devices?search=Router&status=online`
15. **Backend Response**: 
    ```json
    [
      {"device_id": "RTR-001", "name": "Core Router", "status": "online"},
      {"device_id": "RTR-002", "name": "Edge Router", "status": "online"},
    ]
    ```
16. **State Update**: `setFilteredDevices([...])`
17. **Re-render**: Table shows only online routers (2 devices)
18. **Summary Cards**: Still show totals from `allDevices` (27 total, 20 online, 7 offline)

---

## Important Implementation Details

### 1. Summary Cards Never Change
```typescript
// Summary cards based on allDevices (full database)
<div className="card total">
  <div className="card-value">{summary?.total_devices || 0}</div>
  <div className="card-label">Total Devices</div>
</div>
```

**Why?** Shows true database counts regardless of filtered view.

### 2. Empty State Logic
```typescript
if (filteredDevices.length === 0) {
  if (allDevices.length === 0) {
    // "No devices found" - database is empty
  } else {
    // "No devices match your filters" - filters removed all results
  }
}
```

### 3. Filter State Management
```typescript
// Controlled inputs - React is source of truth
<input
  value={searchInput}
  onChange={handleSearchChange}
/>
```

### 4. Null Handling
```typescript
// Convert empty string to null for "All" options
const value = e.target.value || null;
onStatusChange(value);
```

---

## API Query Parameter Reference

### Search Parameter
- **Parameter**: `search=<string>`
- **Backend Logic**: Case-insensitive substring match against `device_id` OR `name`
- **Example**: `?search=Router` matches "Router", "router", "Core Router", "RTR-001" (if search text is in name or ID)

### Status Parameter
- **Parameter**: `status=<online|offline>`
- **Backend Logic**: Exact match on status field
- **Example**: `?status=online` returns only online devices

### Device Type Parameter
- **Parameter**: `device_type=<router|switch|server>`
- **Backend Logic**: Exact match on device_type field
- **Example**: `?device_type=router` returns only router devices

### Combined Filters
- **Example**: `?search=Server&status=online&device_type=server`
- **Result**: Returns devices matching ALL criteria (AND logic, not OR)
- **Backend Order**: Search → Status → Device Type (sequential filters)

---

## Performance Considerations

1. **Backend Filtering**: All filtering done server-side (no client-side filtering)
2. **Query Parameters**: Efficiently passed via URL (no POST body needed)
3. **State Updates**: Minimal re-renders (only when filter values change)
4. **Summary Calculation**: Done once from full dataset (27 devices)
5. **API Calls**: One call per filter change (debouncing not implemented in this level)

---

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Filters not working | Query params not passed to API | Check URLSearchParams building in api.ts |
| Empty table after typing search | Search parameter not sent | Verify handleSearch calls fetchDevices |
| Summary cards change with filter | Using filteredDevices instead of allDevices | Use allDevices for summary calculation |
| "All" option not resetting | Not converting empty string to null | Ensure handlers pass null for empty select |
| Clear Filters button not showing | isFiltered boolean wrong | Check all three filter values in condition |

---

## Testing Checklist

- [ ] Type in search input → table updates
- [ ] Select status filter → table updates
- [ ] Select device type → table updates
- [ ] Combine all three filters → results filtered correctly
- [ ] Click "Clear Filters" → all filters reset, full table shows
- [ ] Summary cards stay constant (not affected by filters)
- [ ] Empty state shows "No devices match" (not "No devices found")
- [ ] Resize browser → responsive layout works
- [ ] Refresh page → state resets, all devices shown
- [ ] Check Network tab → query params in URL
- [ ] Verify backend returns expected filtered results

---

## Code Examples

### Using DeviceFilters Component
```tsx
<DeviceFilters
  currentSearch={searchQuery}
  currentStatus={statusFilter}
  currentType={typeFilter}
  onSearch={handleSearch}
  onStatusChange={handleStatusChange}
  onTypeChange={handleTypeChange}
  onClearFilters={handleClearFilters}
/>
```

### Calling API with Filters
```tsx
const devices = await deviceService.getDevices(
  "Router",      // search
  "online",      // status
  "router"       // device_type
);
// Makes request: GET /devices?search=Router&status=online&device_type=router
```

### Handler Implementation
```tsx
const handleSearch = (search: string) => {
  setSearchQuery(search);
  fetchDevices(search, statusFilter, typeFilter);
};
```

---

## Debugging Tips

1. **Check Network Tab**: Inspect query string in GET request URL
2. **Console Logs**: Add `console.log('Filters:', {searchQuery, statusFilter, typeFilter})`
3. **Backend Response**: Log what server returns for given filters
4. **State Values**: Log filter state before API call
5. **Empty Array**: Verify backend returns empty array `[]` when no matches

---

**Last Updated**: December 3, 2024  
**Status**: Complete and Tested ✅
