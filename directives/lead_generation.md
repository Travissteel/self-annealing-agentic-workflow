# Lead Generation & Enrichment

> Scrape, enrich, and prepare B2B leads for outbound campaigns

## Goal

- Source targeted B2B leads from multiple channels
- Enrich with email, phone, company data
- Score and segment for outreach
- Output ready-for-campaign lead lists

---

## Inputs

### Required
| Input | Type | Description | Example |
|-------|------|-------------|---------|
| target_niche | string | Industry/role to target | "dental practice owners", "SaaS founders" |
| geography | list | Target locations | ["United States", "Australia"] |
| lead_count | int | Target quantity | 500 |
| output_destination | string | Where to store results | "google_sheet_id" or "airtable_base" |

### Optional
| Input | Type | Default | Description |
|-------|------|---------|-------------|
| company_size | string | "all" | Filter by size |
| revenue_range | string | "all" | Filter by revenue |
| enrichment_level | string | "email" | "basic", "email", "full" |
| source_preference | string | "linkedin" | "linkedin", "google_maps", "industry_specific" |

---

## Tools & Scripts

### Execution Scripts
| Script | Purpose | Location |
|--------|---------|----------|
| scrape_leads_apify.py | Multi-source scraping | `execution/` |
| enrich_leads.py | Email/phone enrichment | `execution/` |
| score_leads.py | Lead scoring algorithm | `execution/` |
| export_leads.py | Format and export | `execution/` |

### External APIs/MCPs
| Service | Purpose | Auth Required |
|---------|---------|---------------|
| Apify | LinkedIn/Google scraping | APIFY_API_TOKEN |
| AnyMailFinder | Email enrichment | ANYMAILFINDER_API_KEY |
| Hunter.io | Email verification | HUNTER_API_KEY |
| Clearbit | Company enrichment | CLEARBIT_API_KEY |
| Apollo.io | Full enrichment | APOLLO_API_KEY |

---

## Lead Sources

### 1. LinkedIn (via Apify)
**Best for:** B2B, decision makers, specific roles
**Actors:** 
- `apify/linkedin-profile-scraper`
- `apify/linkedin-company-scraper`
- Sales Navigator search exports

### 2. Google Maps (via Apify)
**Best for:** Local businesses, practices, storefronts
**Actors:**
- `apify/google-maps-scraper`
- Location-based searches

### 3. Industry Directories
**Best for:** Niche professionals (dentists, lawyers, etc.)
**Sources:**
- Professional association directories
- Certification body listings
- Review site scrapes

### 4. Job Boards (Intent Signal)
**Best for:** Companies actively hiring = budget available
**Sources:**
- Indeed job listings
- LinkedIn job posts
- Company career pages

---

## Process (Step-by-Step)

### Phase 1: Source Selection
1. Analyze target niche characteristics
2. Select optimal source(s)
3. Define search criteria and filters
4. Estimate available lead volume

### Phase 2: Test Scrape
1. Run test scrape of ~25-50 leads
2. Evaluate quality:
   - Relevance to target: ≥80%
   - Data completeness: ≥60% have key fields
   - Deduplication rate: <20%
3. Adjust filters if needed
4. Log test to `.tmp/lead_tests/`

### Phase 3: Full Scrape
1. Scale to target lead count
2. Handle pagination and rate limits
3. Deduplicate across sources
4. Store raw in `.tmp/leads_raw.json`

### Phase 4: Enrichment
1. **Basic:** Normalize names, companies
2. **Email:** Find business emails via:
   - Pattern matching (first.last@company.com)
   - AnyMailFinder API
   - Hunter.io verification
3. **Full:** Add company data (revenue, size, tech stack)

### Phase 5: Scoring & Segmentation
1. Score leads based on:
   - Data completeness (0-25)
   - Company fit (0-25)
   - Engagement signals (0-25)
   - Recency (0-25)
2. Segment into tiers: Hot / Warm / Nurture
3. Prioritize for outreach order

### Phase 6: Export
1. Format for destination (Sheet, Airtable, CSV)
2. Add campaign tracking columns
3. Generate summary statistics
4. Deliver and notify

---

## Outputs

### Deliverables (Cloud)
| Output | Format | Location |
|--------|--------|----------|
| Lead list | Google Sheet/Airtable | Specified destination |
| Campaign-ready CSV | CSV | Google Drive |
| Summary report | Sheet tab | Same destination |

### Intermediates (Local)
| Output | Format | Location |
|--------|--------|----------|
| Raw scrape data | JSON | `.tmp/leads_raw.json` |
| Test results | JSON | `.tmp/lead_tests/` |
| Enrichment logs | JSON | `.tmp/enrichment_logs/` |
| Failed enrichments | JSON | `.tmp/failed_enrichments.json` |

---

## Lead Schema

```json
{
  "id": "uuid",
  "first_name": "string",
  "last_name": "string",
  "full_name": "string",
  "email": "string",
  "email_verified": "boolean",
  "phone": "string",
  "linkedin_url": "string",
  "title": "string",
  "company_name": "string",
  "company_casual": "string (for personalization)",
  "company_website": "string",
  "company_linkedin": "string",
  "company_size": "string",
  "company_industry": "string",
  "location_city": "string",
  "location_state": "string",
  "location_country": "string",
  "source": "string",
  "scraped_date": "ISO date",
  "score": "int (0-100)",
  "tier": "hot|warm|nurture",
  "notes": "string"
}
```

---

## Personalization Fields

For effective outreach, always include:

| Field | Purpose | Example |
|-------|---------|---------|
| first_name | Greeting | "Hi John" |
| company_casual | Natural reference | "over at Acme" vs "at Acme Inc." |
| title | Role acknowledgment | "as a Practice Manager" |
| location_city | Local reference | "here in Austin" |
| recent_news | Trigger event | "saw your recent expansion" |

---

## Edge Cases & Constraints

### Known Limitations
- LinkedIn scraping rate limits (~100/day safe)
- Email enrichment ~40-60% hit rate
- Some niches have low online presence
- GDPR considerations for EU leads

### Rate Limits
| Service | Limit | Strategy |
|---------|-------|----------|
| Apify | Varies by plan | Batch and delay |
| AnyMailFinder | 1000/day | Prioritize best leads |
| Hunter | 50 free/month | Use for verification |

### Validation Rules
- Email must pass syntax check
- Phone must be valid format
- Company must have website or LinkedIn
- Dedupe on: email OR (company + title)

---

## Error Handling

### Common Errors
| Error | Cause | Resolution |
|-------|-------|------------|
| Low relevance | Bad search terms | Refine filters |
| High bounce rate | Bad emails | Add verification step |
| Duplicate heavy | Multiple sources | Better dedup logic |
| Rate limited | Too fast | Add delays |

### Self-Annealing Notes

- **Dec 2024:** Created for Unified Growth AI lead gen services
- LinkedIn requires human-like delays (2-5 sec between requests)
- Always casualize company names for better response rates
- AnyMailFinder batch endpoint is 30x faster than single

---

## Cost Estimates

| Component | Cost | Volume |
|-----------|------|--------|
| Apify LinkedIn | ~$0.01/lead | Varies |
| AnyMailFinder | ~$0.02/email | Batch pricing |
| Hunter verification | ~$0.01/check | After find |

**Example:** 1000 enriched leads ≈ $30-50

---

## Example Usage

```
User: "Get me 500 dental practice owners in Texas with emails"

Agent plan:
1. Source: Google Maps (dental practices in Texas cities)
2. Test scrape: 25 leads, check relevance
3. Full scrape: ~600 to get 500 after dedup
4. Enrich: Find emails via pattern + AnyMailFinder
5. Score: Prioritize by practice size indicators
6. Export: Google Sheet with campaign columns

Expected output:
- 500 leads with ~60% email coverage
- Scored and tiered
- Ready for Smartlead/Instantly campaign
```

---

## Changelog

| Date | Change | Author |
|------|--------|--------|
| Dec 2024 | Initial creation | Travis |
