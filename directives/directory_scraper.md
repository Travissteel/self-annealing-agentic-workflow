# Directory Practitioner Scraper

> Scrape practitioner data for directory websites (Hypnotherapy Finder, etc.)

## Goal

- Scrape targeted practitioner listings from various sources
- Clean and normalize data for WordPress/GeoDirectory import
- Output ready-to-import CSV or direct API upload

---

## Inputs

### Required
| Input | Type | Description | Example |
|-------|------|-------------|---------|
| niche | string | Type of practitioner | "hypnotherapist", "dentist" |
| geography | string | Target location | "United States", "California" |
| lead_count | int | Target number of listings | 500 |
| output_sheet_id | string | Google Sheet ID for results | "1abc..." |

### Optional
| Input | Type | Default | Description |
|-------|------|---------|-------------|
| source | string | "google_maps" | Data source to scrape |
| filters | dict | {} | Additional filters (certifications, etc.) |
| test_mode | bool | true | Run test scrape first (25 records) |

---

## Tools & Scripts

### Execution Scripts
| Script | Purpose | Location |
|--------|---------|----------|
| scrape_practitioners.py | Main scraping logic | `execution/` |
| normalize_data.py | Clean and standardize fields | `execution/` |
| upload_to_sheet.py | Write to Google Sheets | `execution/` |

### External APIs/MCPs
| Service | Purpose | Auth Required |
|---------|---------|---------------|
| Apify | Scraping actors | APIFY_API_TOKEN |
| Google Sheets | Data storage | Service account |
| Airtable | Alternative storage | AIRTABLE_API_KEY |

---

## Process (Step-by-Step)

### Phase 1: Setup
1. Validate inputs (niche, geography, count)
2. Select appropriate Apify actor based on source
3. Configure scraping parameters

### Phase 2: Test Scrape
1. Run test scrape of ~25 records
2. Evaluate relevance: target ≥80% match to niche
3. If below threshold:
   - Adjust filters
   - Re-run test
   - Repeat until threshold met
4. Log test results to `.tmp/test_scrape_[timestamp].json`

### Phase 3: Full Scrape
1. Run full scrape to target count
2. Handle rate limits with exponential backoff
3. Store raw results in `.tmp/raw_practitioners.json`

### Phase 4: Data Processing
1. Normalize fields:
   - Full name → first_name, last_name
   - Address → street, city, state, zip
   - Phone → standardized format
   - Website → validated URL
2. Deduplicate by email/phone/address
3. Add metadata columns (scraped_date, source)

### Phase 5: Output
1. Write to Google Sheet
2. Generate import-ready CSV in `.tmp/`
3. Summary statistics

---

## Outputs

### Deliverables (Cloud)
| Output | Format | Location |
|--------|--------|----------|
| Practitioner list | Google Sheet | Specified sheet_id |
| Import file | CSV | Google Drive |

### Intermediates (Local)
| Output | Format | Location |
|--------|--------|----------|
| Raw scrape data | JSON | `.tmp/raw_practitioners.json` |
| Test results | JSON | `.tmp/test_scrape_*.json` |
| Processing logs | TXT | `.tmp/logs/` |

---

## Data Schema

```json
{
  "full_name": "string",
  "first_name": "string",
  "last_name": "string",
  "email": "string (optional)",
  "phone": "string",
  "website": "string (optional)",
  "address_street": "string",
  "address_city": "string",
  "address_state": "string",
  "address_zip": "string",
  "latitude": "float",
  "longitude": "float",
  "specialties": ["string"],
  "certifications": ["string"],
  "source": "string",
  "scraped_date": "ISO date"
}
```

---

## Edge Cases & Constraints

### Known Limitations
- Apify "Global" location not valid; must use specific countries/regions
- Some sources don't provide email addresses
- Rate limits vary by Apify actor

### Rate Limits
- Apify: Varies by plan, typically 100 concurrent requests
- Google Sheets: 100 requests/100 seconds per user

### Validation Rules
- Location filters must be lowercase
- Phone must be valid format before storing
- Dedupe on: email OR (phone + city) OR (name + address)

---

## Error Handling

### Common Errors
| Error | Cause | Resolution |
|-------|-------|------------|
| HTTP 429 | Rate limited | Exponential backoff (2^n seconds) |
| Invalid location | Bad filter | Map to valid region list |
| Actor timeout | Large scrape | Batch into smaller chunks |

### Self-Annealing Notes

- **Dec 2024:** Initial creation for Hypnotherapy Finder project

---

## Example Usage

```
User: "Scrape 500 hypnotherapists in California for my directory"

Agent plan:
1. Set niche="hypnotherapist", geography="California", count=500
2. Run test scrape (25 records)
3. Verify ≥80% are actual hypnotherapists
4. Full scrape
5. Normalize and dedupe
6. Write to specified Google Sheet

Expected output:
- Google Sheet with ~500 practitioner records
- CSV backup in .tmp/
- Summary: "Scraped 487 hypnotherapists. 12 duplicates removed."
```

---

## Changelog

| Date | Change | Author |
|------|--------|--------|
| Dec 2024 | Initial creation | Travis |

