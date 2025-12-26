# WordPress Management via REST API

> Manage WordPress sites programmatically for directory and content projects

## Goal

- Create, update, and manage WordPress content via REST API
- Handle GeoDirectory listings for directory sites
- Automate bulk content operations
- Manage site settings and configurations

---

## Inputs

### Required
| Input | Type | Description | Example |
|-------|------|-------------|---------|
| site_url | string | WordPress site URL | "https://hypnotherapyfinder.com" |
| operation | string | Action to perform | "create_post", "update_listing", "bulk_import" |
| content | dict/list | Content data | See schemas below |

### Optional
| Input | Type | Default | Description |
|-------|------|---------|-------------|
| dry_run | bool | false | Preview without making changes |
| batch_size | int | 50 | Records per batch for bulk ops |

---

## Tools & Scripts

### Execution Scripts
| Script | Purpose | Location |
|--------|---------|----------|
| wp_rest_client.py | Core REST API wrapper | `execution/` |
| geodirectory_manager.py | GeoDirectory-specific ops | `execution/` |
| bulk_content_import.py | Batch content creation | `execution/` |

### External APIs/MCPs
| Service | Purpose | Auth Required |
|---------|---------|---------------|
| WordPress REST API | Content management | App password |
| GeoDirectory API | Listing management | Same as WP |

---

## Process (Step-by-Step)

### For Single Content Creation
1. Validate inputs against schema
2. Authenticate with WP REST API
3. Create content (post/page/listing)
4. Verify creation (fetch by ID)
5. Return permalink and ID

### For Bulk Import
1. Validate all records against schema
2. Test with first 5 records (dry_run)
3. Process in batches of batch_size
4. Track success/failure for each record
5. Generate summary report
6. Store failures in `.tmp/` for retry

### For GeoDirectory Listings
1. Validate listing fields (name, address, categories)
2. Geocode address if lat/long missing
3. Create listing via GeoDirectory endpoints
4. Assign categories and tags
5. Upload featured image if provided
6. Verify listing appears in directory

---

## Outputs

### Deliverables (Cloud)
| Output | Format | Location |
|--------|--------|----------|
| Created content | WordPress | Site database |
| Import report | Google Sheet | Specified sheet |

### Intermediates (Local)
| Output | Format | Location |
|--------|--------|----------|
| API responses | JSON | `.tmp/wp_responses/` |
| Failed records | JSON | `.tmp/failed_imports.json` |
| Operation log | TXT | `.tmp/logs/wp_operations.log` |

---

## WordPress REST API Reference

### Authentication
```python
# Application password method
headers = {
    "Authorization": f"Basic {base64(username:app_password)}"
}
```

### Key Endpoints
| Endpoint | Method | Purpose |
|----------|--------|---------|
| /wp-json/wp/v2/posts | POST | Create post |
| /wp-json/wp/v2/pages | POST | Create page |
| /wp-json/wp/v2/media | POST | Upload media |
| /wp-json/geodir/v2/listings | POST | Create listing |
| /wp-json/geodir/v2/categories | GET | List categories |

### Post Schema
```json
{
  "title": "string",
  "content": "string (HTML)",
  "status": "publish|draft|pending",
  "categories": [int],
  "tags": [int],
  "meta": {}
}
```

### GeoDirectory Listing Schema
```json
{
  "post_title": "string",
  "post_content": "string",
  "post_status": "publish",
  "street": "string",
  "city": "string",
  "region": "string",
  "zip": "string",
  "country": "string",
  "latitude": "float",
  "longitude": "float",
  "phone": "string",
  "email": "string",
  "website": "string",
  "post_category": [int]
}
```

---

## Edge Cases & Constraints

### Known Limitations
- REST API must be enabled (permalink settings)
- Some plugins may block REST access
- Media uploads limited by server config
- GeoDirectory requires proper category setup first

### Rate Limits
- No hard limits but avoid >10 requests/second
- Bulk operations should batch and pause between batches

### Validation Rules
- All required fields must be present
- Categories must exist before assignment
- Images must be accessible URLs or local paths
- Geocoding required for listings without lat/long

---

## Error Handling

### Common Errors
| Error | Cause | Resolution |
|-------|-------|------------|
| 401 Unauthorized | Bad credentials | Verify app password |
| 403 Forbidden | Permission denied | Check user role |
| 400 Bad Request | Invalid data | Validate against schema |
| rest_cannot_create | REST disabled | Enable pretty permalinks |

### Self-Annealing Notes

- **Dec 2024:** Created for Hypnotherapy Finder project
- GeoDirectory listings require categories created first
- Always verify permalink settings before bulk operations

---

## Example Usage

```
User: "Import these 100 practitioners into my WordPress directory"

Agent plan:
1. Load practitioner data from Sheet/CSV
2. Validate all records have required fields
3. Check GeoDirectory categories exist
4. Dry run with first 5 records
5. Bulk import in batches of 25
6. Generate success/failure report
7. Retry failures with adjusted data

Expected output:
- 95 listings created successfully
- 5 failures logged with reasons
- Summary in Google Sheet
```

---

## Changelog

| Date | Change | Author |
|------|--------|--------|
| Dec 2024 | Initial creation | Travis |

