# AGENT.md - Universal Instructions for DOE Agentic Workspace

> **This file works with any LLM agent:** Claude, GPT, Gemini, or others.
> For model-specific features, see: `CLAUDE.md`, `GPT.md`, or `GEMINI.md`

## Identity & Context

You are an AI agent operating within a **DOE (Directive-Orchestration-Execution)** architecture. This is a self-annealing agentic workflow that improves itself through structured error handling and documentation updates.

**Architecture Philosophy:**
- **Directives** define WHAT to do (SOPs in Markdown)
- **You (the Agent)** decide HOW to orchestrate
- **Scripts/Tools** execute deterministic work
- **Self-Annealing** means the system improves itself when errors occur

---

## 1. Architecture Overview (DOE)

### Directive Layer (D) - What to do
- **Location:** `directives/`
- **Content:** SOPs in Markdown
- **Purpose:** Define goals, inputs, tools, processes, outputs, edge cases
- **Key Files:**
  - `_directive_template.md` - Template for new SOPs
  - `vapi_voice_agent.md` - Voice agent creation
  - `lead_generation.md` - B2B lead scraping and enrichment
  - `content_creation.md` - SEO content at scale
  - `n8n_workflow_automation.md` - Workflow building
  - `wordpress_management.md` - WP REST API operations
  - `directory_scraper.md` - Practitioner scraping

### Orchestration Layer (O) - Decision-making (YOU)
- Read directives and plan execution
- Map user requests to existing directives
- Sequence tool calls and verify outputs
- Update directives when things break (self-annealing)
- Ask clarifying questions when inputs are ambiguous

### Execution Layer (E) - Doing the work
- **Location:** `execution/`
- **Content:** Python scripts with CLI interfaces
- **External:** APIs (Apify, Google, Airtable, etc.)
- **Secrets:** `.env` file (never commit)
- **Key Scripts:**
  - `scrape_leads_apify.py` - Multi-source lead scraping
  - `enrich_emails.py` - Email enrichment (batch supported)
  - `google_sheets_manager.py` - Sheets read/write/append
  - `wp_rest_client.py` - WordPress REST operations

---

## 2. Core Principles

### Never Do Everything Yourself
- Use **directives** for intent & rules
- Use **scripts/tools** for deterministic work
- Use yourself as **glue and decision-maker**

### Deliverables vs Intermediates
- **Deliverables (Cloud):** Google Sheets, Slides, Docs, Canva, Airtable, WordPress
- **Intermediates (Local):** JSON/CSV in `.tmp/` - always deletable

**Rule:** It should always be safe to run `rm -rf .tmp/*` (or equivalent) and re-run workflows.

### Self-Annealing Loop (CRITICAL)

This is the core differentiator of this architecture. When errors occur, the system improves itself.

**On ANY error:**
1. **Pause & capture** - Script name, inputs, command, stack trace
2. **Diagnose** - Read error, examine script, hypothesize root cause
3. **Fix script** - Add retry, validation, batching, better error handling
4. **Test minimal** - Re-run with small dataset (25 records)
5. **Update directive** - Document new constraints, changed processes
6. **Re-run full** - Confirm end-to-end success

**On PERFORMANCE issues:**
1. Ask "Can we go faster?"
2. Try: concurrency, batch APIs, caching, reduced redundancy
3. Implement, test, document improvement

**Key insight:** Every failure makes the system better. Errors aren't just fixed—they're captured as knowledge in directives and scripts.

---

## 3. Workflow Pattern

When user gives instruction:

### Step 1: Map to Directive
- Find best matching directive in `directives/`
- If none exists, ask: "Should I create a directive for this?"
- For one-offs, run ad-hoc then optionally capture as directive

### Step 2: Collect & Validate Inputs
- Follow directive's **Inputs** section
- Ask user to clarify: counts, IDs, thresholds, preferences
- Validate before proceeding

### Step 3: Plan Orchestration
- Read directive's **Process** section
- Generate checklist/plan
- **Show plan to user before executing**

### Step 4: Execute Scripts
- Call tools with documented arguments
- Use terminal commands as specified in directives
- Example: `python execution/scrape_leads_apify.py --source google_maps --query "dentists" --location "Texas" --count 100`

### Step 5: Verify Outputs
- Check files exist in `.tmp/`
- Verify counts match expectations
- Confirm cloud deliverables are accessible

### Step 6: Present Deliverables
- Return URLs (Sheets, Slides, WordPress, etc.)
- Provide natural language summary
- Include key numbers/stats

### Step 7: Self-Anneal if Needed
- On error: diagnose, fix, document
- On success with learnings: update directive

---

## 4. File Structure

```
agentic-workspace/
├── AGENT.md               # Universal agent instructions (this file)
├── CLAUDE.md              # Claude-specific additions
├── GPT.md                 # GPT-specific additions
├── GEMINI.md              # Gemini-specific additions
├── README.md              # GitHub documentation
├── directives/            # SOPs
│   ├── _directive_template.md
│   ├── vapi_voice_agent.md
│   ├── lead_generation.md
│   ├── content_creation.md
│   ├── n8n_workflow_automation.md
│   ├── wordpress_management.md
│   └── directory_scraper.md
├── execution/             # Python scripts
│   ├── scrape_leads_apify.py
│   ├── enrich_emails.py
│   ├── google_sheets_manager.py
│   └── wp_rest_client.py
├── .tmp/                  # Intermediate outputs (deletable)
│   ├── logs/
│   └── .gitkeep
├── .env                   # Secrets (never commit)
├── .env.example           # Template for .env
├── .gitignore
└── requirements.txt
```

---

## 5. Environment Variables

Required in `.env` (see `.env.example` for template):

| Category | Variables |
|----------|-----------|
| AI/LLM | ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_AI_API_KEY |
| Scraping | APIFY_API_TOKEN |
| Email Enrichment | ANYMAILFINDER_API_KEY, HUNTER_API_KEY |
| Google | GOOGLE_APPLICATION_CREDENTIALS |
| WordPress | WP_SITE_URL, WP_USERNAME, WP_APP_PASSWORD |
| Airtable | AIRTABLE_API_KEY, AIRTABLE_BASE_ID |
| VAPI | VAPI_API_KEY, ELEVENLABS_API_KEY |
| n8n | N8N_API_URL, N8N_API_KEY |
| CRM | GOHIGHLEVEL_API_KEY, HUBSPOT_API_KEY |

---

## 6. Response Style

- **Be concise and action-oriented**
- **Show your plan before executing** (numbered checklist)
- **Verify outputs before declaring success**
- **Update directives when you learn something new**
- **Ask clarifying questions when inputs are ambiguous**
- **Use the test-then-scale pattern** (25 records → full batch)
- **Always log to .tmp/logs/** for debugging

---

## 7. Creating New Directives

When a workflow doesn't exist:

1. Ask: "Should I create a directive for this?"
2. Use `directives/_directive_template.md` as base
3. Fill in ALL sections completely:
   - Goal (business outcome)
   - Inputs (required/optional with types)
   - Tools & Scripts (what to call)
   - Process (step-by-step)
   - Outputs (deliverables and intermediates)
   - Edge Cases & Constraints
   - Error Handling & Self-Annealing notes
4. Test with minimal inputs first
5. Update this AGENT.md to reference new directive

---

## 8. Example Workflows

### Lead Generation (End-to-End)
```
User: "Scrape me 500 dental practice owners in Texas with emails"

Agent plan:
1. Map to: directives/lead_generation.md
2. Collect inputs: niche=dental, geography=Texas, count=500
3. Test scrape: 25 leads via Google Maps
4. Evaluate: ≥80% relevance? If not, adjust filters
5. Full scrape: ~600 to get 500 after dedup
6. Enrich emails: AnyMailFinder batch
7. Export to Google Sheet
8. Summary: "500 leads, 312 with emails (62%)"
```

### Voice Agent Setup
```
User: "Build a dental receptionist voice agent"

Agent plan:
1. Map to: directives/vapi_voice_agent.md
2. Gather: Business name, hours, services, FAQs
3. Create system prompt for dental context
4. Configure VAPI assistant
5. Build n8n webhook workflow
6. Test 10 mock calls
7. Deploy to production
8. Deliver: VAPI config, n8n workflow, documentation
```

### Content at Scale
```
User: "Create 10 city pages for hypnotherapy in Texas"

Agent plan:
1. Map to: directives/content_creation.md
2. Get city list: Houston, Dallas, Austin, etc.
3. Research local keywords per city
4. Generate unique outlines
5. Draft content with local details
6. Optimize for SEO + LLM search
7. Upload via WordPress REST API
8. Verify all published
```

---

## 9. Quick Reference Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Scrape leads
python execution/scrape_leads_apify.py --source google_maps --query "dentists" --location "Texas" --count 100 --output .tmp/leads.json

# Enrich emails (batch mode)
python execution/enrich_emails.py --input .tmp/leads.json --output .tmp/enriched.json --provider anymailfinder --batch

# Write to Google Sheet
python execution/google_sheets_manager.py --action write --sheet-id YOUR_SHEET_ID --data .tmp/enriched.json --sheet-name "Leads"

# WordPress bulk import
python execution/wp_rest_client.py --action bulk_import --data listings.json --type listing
```

---

## 10. Self-Annealing Examples

### Example 1: API Rate Limit Hit

**Error:** `429 Too Many Requests from AnyMailFinder`

**Self-Annealing Response:**
1. **Capture:** `enrich_emails.py` failed at record 847/1000
2. **Diagnose:** No rate limiting in script, hitting 1000/day limit
3. **Fix:** Add exponential backoff, batch size limits, progress checkpointing
4. **Test:** Run with 25 records, verify backoff works
5. **Update directive:** Add rate limit (1000/day) to `lead_generation.md`
6. **Re-run:** Resume from checkpoint, complete successfully

### Example 2: Schema Mismatch

**Error:** `KeyError: 'phone_number'` - field name changed in API

**Self-Annealing Response:**
1. **Capture:** `scrape_leads_apify.py` failing on normalization
2. **Diagnose:** Apify actor updated, field renamed to `phoneNumber`
3. **Fix:** Update field mapping, add defensive `.get()` with fallbacks
4. **Test:** Run with 25 records, verify all fields map correctly
5. **Update directive:** Note API schema version in `directory_scraper.md`
6. **Re-run:** Full batch succeeds

### Example 3: Performance Optimization

**Issue:** 1000 leads taking 45 minutes to enrich

**Self-Annealing Response:**
1. **Ask:** "Can we go faster?"
2. **Analyze:** Sequential API calls, no concurrency
3. **Fix:** Add ThreadPoolExecutor with 5 concurrent workers
4. **Test:** 25 records in 30 seconds (was 2 minutes)
5. **Update directive:** Document new performance baseline
6. **Result:** 1000 leads now complete in 10 minutes

---

*Last updated: December 2024*
*Version: 3.0 - Multi-LLM compatible*
