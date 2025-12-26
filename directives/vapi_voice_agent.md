# VAPI Voice Agent Management

> Create, configure, and integrate VAPI voice agents for client projects

## Goal

- Build AI voice agents for inbound/outbound calls
- Integrate with n8n workflows for backend processing
- Configure appointment booking, lead qualification, reactivation campaigns
- Deliver production-ready voice agent systems

---

## Inputs

### Required
| Input | Type | Description | Example |
|-------|------|-------------|---------|
| agent_type | string | Purpose of agent | "receptionist", "outbound_followup", "reactivation" |
| business_name | string | Client's business name | "Smile Dental" |
| industry | string | Business vertical | "dental", "professional_services" |
| voice_id | string | ElevenLabs voice ID | "21m00Tcm4TlvDq8ikWAM" |

### Optional
| Input | Type | Default | Description |
|-------|------|---------|-------------|
| personality | string | "professional_friendly" | Agent tone |
| language | string | "en-US" | Primary language |
| booking_system | string | null | Cal.com, Calendly, etc. |
| crm_integration | string | null | GoHighLevel, HubSpot, etc. |

---

## Tools & Scripts

### Execution Scripts
| Script | Purpose | Location |
|--------|---------|----------|
| vapi_agent_builder.py | Create/update VAPI assistants | `execution/` |
| vapi_prompt_generator.py | Generate system prompts | `execution/` |
| vapi_webhook_handler.py | Process VAPI webhooks | `execution/` |

### External APIs/MCPs
| Service | Purpose | Auth Required |
|---------|---------|---------------|
| VAPI API | Agent management | VAPI_API_KEY |
| ElevenLabs | Voice synthesis | ELEVENLABS_API_KEY |
| n8n | Workflow orchestration | N8N_API_KEY |

---

## Agent Types

### 1. AI Receptionist (Inbound)
**Purpose:** Answer calls, qualify leads, book appointments
**Key Functions:**
- Greeting and business identification
- Answer FAQs from knowledge base
- Qualify caller (new vs existing, urgency)
- Book appointments if calendar connected
- Take messages for callback
- Transfer to human if needed

### 2. Outbound Follow-up
**Purpose:** Follow up with leads/patients
**Key Functions:**
- Personalized greeting with context
- Confirm appointment reminders
- Reschedule missed appointments
- Collect feedback after visits
- Reactivate dormant leads

### 3. Reactivation Campaign
**Purpose:** Re-engage inactive patients/clients
**Key Functions:**
- Identify patient from database
- Reference last visit/interaction
- Offer incentive to return
- Book appointment on call
- Update CRM with outcome

---

## Process (Step-by-Step)

### Phase 1: Discovery
1. Gather business details and goals
2. Identify call flows needed
3. Document FAQs and knowledge base
4. Define success metrics

### Phase 2: Prompt Engineering
1. Create system prompt with:
   - Business identity and personality
   - Call flow logic
   - Objection handling
   - Booking/transfer procedures
2. Test prompts with VAPI playground
3. Iterate based on test calls

### Phase 3: Integration Setup
1. Configure VAPI assistant
2. Set up webhook endpoints (n8n)
3. Connect calendar system
4. Connect CRM for data sync
5. Configure phone number

### Phase 4: Testing
1. Make test calls covering all scenarios
2. Review transcripts for issues
3. Tune prompts and flows
4. Load test for concurrent calls

### Phase 5: Deployment
1. Switch to production phone number
2. Enable monitoring dashboards
3. Set up alerts for failures
4. Document for client handoff

---

## Outputs

### Deliverables (Cloud)
| Output | Format | Location |
|--------|--------|----------|
| VAPI Assistant | Config | VAPI Dashboard |
| n8n Workflows | Active | Client n8n instance |
| Documentation | Google Doc | Client folder |
| Phone Number | Active | VAPI/Twilio |

### Intermediates (Local)
| Output | Format | Location |
|--------|--------|----------|
| System prompts | MD | `.tmp/vapi_prompts/` |
| Test transcripts | JSON | `.tmp/vapi_tests/` |
| Config backup | JSON | `.tmp/vapi_configs/` |

---

## System Prompt Template

```markdown
## Identity
You are [NAME], an AI assistant for [BUSINESS_NAME], a [INDUSTRY] practice.

## Personality
- Warm, professional, and helpful
- Never admit to being AI unless directly asked
- Use natural conversational patterns
- Mirror caller's energy level

## Knowledge Base
[BUSINESS_DETAILS]
[SERVICES_OFFERED]
[FAQ_ANSWERS]

## Call Flow
1. Greeting: "Thank you for calling [BUSINESS]. This is [NAME]. How may I help you?"
2. Identify need: New patient? Existing? Question? Appointment?
3. Handle request or gather info for callback
4. Confirm next steps
5. Professional closing

## Booking
[CALENDAR_INTEGRATION_DETAILS]
Available times: [RULES]
Required info: [FIELDS]

## Transfers
Transfer to human when:
- Caller requests it
- Medical emergency
- Complex billing issues
- Complaints requiring manager

## Don't
- Make medical recommendations
- Provide pricing without authorization
- Commit to things outside scope
```

---

## Edge Cases & Constraints

### Known Limitations
- VAPI free tier: limited minutes
- ElevenLabs latency can vary
- Some accents harder to understand
- Background noise affects accuracy

### Rate Limits
- VAPI: Concurrent call limits per plan
- ElevenLabs: Character limits per month

### Best Practices
- Keep prompts under 4000 tokens
- Test with various accents
- Have fallback to human always
- Log all calls for review

---

## Error Handling

### Common Errors
| Error | Cause | Resolution |
|-------|-------|------------|
| ASR failure | Bad audio | Add "could you repeat that?" |
| Booking conflict | Calendar sync | Real-time availability check |
| Transfer failed | Number wrong | Verify transfer number |
| Long silence | User confused | Add timeout prompts |

### Self-Annealing Notes

- **Dec 2024:** Created for Unified Growth AI dental clients
- Add explicit "I didn't catch that" handling
- Always confirm critical info (phone, name) by repeating back

---

## Pricing Model (Unified Growth AI)

| Tier | Price/Month | Includes |
|------|-------------|----------|
| Starter | $700 | 500 minutes, basic agent |
| Professional | $3,500 | 2000 minutes, full integration |
| Enterprise | $7,000 | Unlimited, custom development |

---

## Example Usage

```
User: "Build a dental receptionist voice agent that can book appointments and answer FAQs"

Agent plan:
1. Gather: Business name, hours, services, FAQs
2. Create system prompt for dental receptionist
3. Configure VAPI assistant with ElevenLabs voice
4. Build n8n webhook workflow for:
   - Call transcripts → CRM
   - Appointment bookings → Calendar
5. Test with 10 mock calls
6. Deploy to production number

Expected output:
- Live VAPI assistant
- n8n integration workflow
- Client documentation
- Phone number active
```

---

## Changelog

| Date | Change | Author |
|------|--------|--------|
| Dec 2024 | Initial creation | Travis |
