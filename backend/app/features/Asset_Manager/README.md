# Asset Manager API Documentation

## Overview
The Asset Manager module provides functionality for managing regions, sites, and asset assignments within a multi-tenant environment. All operations are scoped to the current tenant.

## API Endpoints for Postman Testing

### Base URL: `http://localhost:8000`

---

## 1. Region Management

### Create Region
```
POST /api/regions
Content-Type: application/json

Body:
{
  "region_name": "India"
}

Response (201):
{
  "status": "created",
  "region": {
    "region_id": "uuid",
    "region_name": "India",
    "tenant_id": "T1"
  }
}
```

### Get All Regions
```
GET /api/regions

Response (200):
[
  {
    "region_id": "uuid",
    "region_name": "India",
    "tenant_id": "T1"
  }
]
```

---

## 2. Site Management

### Create Site
```
POST /api/sites
Content-Type: application/json

Body:
{
  "region_id": "uuid-from-region-creation",
  "site_name": "Hyderabad"
}

Response (201):
{
  "status": "created",
  "site": {
    "site_id": "uuid",
    "site_name": "Hyderabad",
    "region_id": "uuid",
    "region_name": "India"
  }
}
```

### Get All Sites
```
GET /api/sites

Response (200):
{
  "sites": [
    {
      "site_id": "uuid",
      "site_name": "Hyderabad",
      "region_id": "uuid",
      "region_name": "India"
    }
  ]
}
```

### Delete Site (Normal)
```
DELETE /api/sites/{site_id}

Response (200) - Success:
{
  "status": "deleted",
  "site_id": "uuid",
  "message": "Site deleted successfully."
}

Response (409) - Conflict if assets assigned:
{
  "status": "conflict",
  "code": "site_in_use",
  "message": "Site has X assigned assets. Unassign them or use force delete to proceed.",
  "dependencies": {
    "meta_asset_count": X,
    "asset_ids": ["uuid1", "uuid2", ...]
  }
}
```

### Delete Site (Force)
```
DELETE /api/sites/{site_id}?force=true

Response (200):
{
  "status": "force_deleted",
  "site_id": "uuid",
  "unassigned_assets": ["uuid1", "uuid2", ...],
  "message": "Site deleted and assets unassigned."
}
```

---

## 3. Asset Management

### Get Available Assets (Unassigned)
```
GET /api/assets/available

Response (200):
{
  "available": [
    {
      "asset_id": "uuid",
      "asset_name": "Router-1",
      "asset_type": "Network",
      "vendor": "Cisco",
      "model": "XR1000",
      "selected_flag": false,
      "site_id": null
    }
  ]
}
```

### Get Assets for Specific Site
```
GET /api/assets?site_id=uuid

Response (200):
{
  "site_id": "uuid",
  "assets": [
    {
      "asset_id": "uuid",
      "asset_name": "Router-1",
      "asset_type": "Network",
      "vendor": "Cisco",
      "model": "XR1000",
      "selected_flag": true,
      "site_id": "uuid"
    }
  ]
}
```

### Assign Assets to Site
```
POST /api/assets/select
Content-Type: application/json

Body:
{
  "site_id": "uuid",
  "asset_ids": ["uuid1", "uuid2", "uuid3"]
}

Response (200) - All Success:
{
  "status": "assigned",
  "assigned": ["uuid1", "uuid2", "uuid3"]
}

Response (200) - Partial Conflict:
{
  "status": "partial_conflict",
  "message": "Some assets were already assigned",
  "assigned": ["uuid1"],
  "failed": ["uuid2", "uuid3"]
}
```

### Unassign Assets from Site
```
POST /api/assets/unassign
Content-Type: application/json

Body:
{
  "site_id": "uuid",
  "asset_ids": ["uuid1", "uuid2"]
}

Response (200):
{
  "status": "unassigned",
  "unassigned": ["uuid1", "uuid2"]
}
```

---

## Testing Flow in Postman

1. **Create Region**: POST `/api/regions` with region name
2. **Create Site**: POST `/api/sites` with region_id from step 1
3. **Check Available Assets**: GET `/api/assets/available`
4. **Assign Assets**: POST `/api/assets/select` with site_id and asset_ids
5. **View Site Assets**: GET `/api/assets?site_id=X`
6. **Unassign Assets**: POST `/api/assets/unassign`
7. **Delete Site**: DELETE `/api/sites/{site_id}`

## Key Features

- **Tenant Isolation**: All operations scoped to tenant_id
- **Concurrency Safe**: Atomic asset assignments prevent conflicts
- **Audit Trail**: All changes logged in asset_allocation_history
- **Transaction Safety**: Rollback on failures
- **Force Delete**: Option to delete sites with assigned assets

## Authentication Required

All endpoints require a valid JWT token in the Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

Get a token by logging in through `/auth/login` first.

## Notes
- All UUIDs are auto-generated
- Tables already exist in cloud database
- **Proper tenant isolation**: tenant_id extracted from JWT token
- **Transaction safety**: All operations use proper database transactions
- **Audit trail**: All asset changes logged in asset_allocation_history
- **Error handling**: Standardized error responses with status/code/message format
- **Pydantic validation**: All requests/responses use proper Pydantic models

## Error Response Format
All errors follow this standardized format:
```json
{
  "status": "error",
  "code": "specific_error_code",
  "message": "Human readable error message"
}
```