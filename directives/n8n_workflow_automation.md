# N8N Workflow Automation

> Create, manage, and document n8n workflows for client automation projects

## Goal

- Design and build n8n workflows for client deliverables
- Integrate VAPI voice agents with backend systems
- Create lead enrichment and CRM automation flows
- Document workflows for handoff and maintenance

---

## Inputs

### Required
| Input | Type | Description | Example |
|-------|------|-------------|---------|
| workflow_type | string | Category of workflow | "lead_enrichment", "vapi_integration", "crm_sync" |
| description | string | What the workflow should do | "When new lead comes in, enrich and add to CRM" |
| triggers | list | What starts the workflow | ["webhook", "schedule", "vapi_call"] |
| integrations | list | Systems to connect | ["airtable", "gohighlevel", "twilio"] |

### Optional
| Input | Type | Default | Description |
|-------|------|---------|-------------|
| client_name | string | null | Client this is for |
| existing_workflow | string | null | Workflow to modify |

---

## Tools & Scripts

### Execution Scripts
| Script | Purpose | Location |
|--------|---------|----------|
| n8n_workflow_builder.py | Generate workflow JSON | `execution/` |
| workflow_documenter.py | Generate docs from workflow | `execution/` |

### External APIs/MCPs
| Service | Purpose | Auth Required |
|---------|---------|---------------|
| n8n API | Workflow management | n8n API key |
| VAPI | Voice agent webhooks | VAPI API key |
| Various CRMs | Data sync | Per-client |

---

## Workflow Categories

### 1. Lead Enrichment
**Trigger:** Webhook from lead source
**Steps:**
1. Receive lead data (name, email, phone, company)
2. Enrich via Clearbit/Apollo/custom APIs
3. Score lead based on criteria
4. Route to appropriate CRM/list
5. Notify sales rep if high-value

### 2. VAPI Voice Agent Integration
**Trigger:** VAPI webhook (call started/ended)
**Steps:**
1. Receive call transcript and metadata
2. Extract key information (appointment requests, questions)
3. Update CRM with call notes
4. Trigger follow-up actions (email, SMS, booking)
5. Update analytics dashboard

### 3. CRM Synchronization
**Trigger:** Schedule or webhook
**Steps:**
1. Pull new/updated records from source
2. Transform data to target schema
3. Upsert to destination CRM
4. Log sync results
5. Alert on failures

### 4. Appointment Booking
**Trigger:** VAPI or web form
**Steps:**
1. Check calendar availability
2. Book appointment
3. Send confirmation (email + SMS)
4. Create CRM record
5. Add to pre-appointment nurture sequence

---

## Process (Step-by-Step)

### Phase 1: Requirements
1. Clarify workflow purpose and success metrics
2. Identify all systems to integrate
3. Document data flow and transformations
4. Define error handling requirements

### Phase 2: Design
1. Map out nodes and connections
2. Identify credentials needed
3. Plan for rate limits and retries
4. Design logging and monitoring

### Phase 3: Build
1. Create workflow in n8n
2. Configure each node
3. Set up credentials
4. Add error handling nodes
5. Test with sample data

### Phase 4: Test
1. Run with test data through each path
2. Verify data transformations
3. Test error scenarios
4. Check rate limit handling

### Phase 5: Deploy & Document
1. Activate workflow
2. Set up monitoring/alerts
3. Generate documentation
4. Create runbook for client

---

## Outputs

### Deliverables (Cloud)
| Output | Format | Location |
|--------|--------|----------|
| Active workflow | n8n | Client's n8n instance |
| Documentation | Google Doc | Client folder |
| Runbook | Notion/Doc | Client folder |

### Intermediates (Local)
| Output | Format | Location |
|--------|--------|----------|
| Workflow JSON | JSON | `.tmp/workflows/` |
| Test results | JSON | `.tmp/workflow_tests/` |

---

## Common Integration Patterns

### VAPI → Airtable
```
VAPI Webhook → Parse Data → Format Record → Airtable Create
```

### Lead Form → GoHighLevel
```
Webhook → Enrich Lead → Score → GHL Create Contact → GHL Add to Pipeline
```

### Appointment → Multi-channel Confirmation
```
Calendar Trigger → Format Messages → [Email Node, SMS Node, Slack Node]
```

---

## Edge Cases & Constraints

### Known Limitations
- n8n cloud has execution limits per tier
- Some APIs have strict rate limits
- Webhook reliability varies by source

### Rate Limits
- GoHighLevel: 100 requests/minute
- Airtable: 5 requests/second
- VAPI: Varies by plan

### Best Practices
- Always include error handling nodes
- Log all external API responses
- Use sub-workflows for reusable logic
- Set up Slack/email alerts for failures

---

## Error Handling

### Common Errors
| Error | Cause | Resolution |
|-------|-------|------------|
| Timeout | Slow API | Increase timeout, add retry |
| Auth failed | Expired token | Refresh credentials |
| Rate limit | Too many requests | Add delay node |
| Data mismatch | Schema change | Update transformation |

### Self-Annealing Notes

- **Dec 2024:** Created for Unified Growth AI client workflows
- VAPI webhooks may have delayed delivery during high volume
- Always test with production-like data volumes

---

## Example Usage

```
User: "Create a workflow that handles incoming VAPI calls and books appointments"

Agent plan:
1. Design workflow: VAPI webhook → Parse → Check availability → Book → Confirm
2. Create in n8n with all nodes
3. Set up calendar integration
4. Add SMS and email confirmation
5. Test with mock call data
6. Document and deploy

Expected output:
- Active n8n workflow
- Documentation with node explanations
- Client runbook with troubleshooting
```

---

## Changelog

| Date | Change | Author |
|------|--------|--------|
| Dec 2024 | Initial creation | Travis |

