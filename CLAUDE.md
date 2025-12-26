# CLAUDE.md - Claude-Specific Agent Instructions

> **Read `AGENT.md` first** - This file contains Claude-specific additions only.

## Claude Code / Claude Desktop Setup

This file is automatically loaded by:
- **Claude Code** (CLI) - Reads from project root
- **Claude Desktop** - Add to Project Knowledge or use MCP filesystem

### MCP Tools Available (Claude Desktop)

When using Claude Desktop with MCP servers configured:
- **Airtable** - Database operations (list_bases, list_records, create_record, etc.)
- **Canva** - Design creation and management
- **Filesystem** - Local file operations (read, write, list directories)
- **Web Search** - Research and fact-checking
- **n8n-mcp** - Workflow documentation reference

### Claude Code Specific

When using Claude Code CLI:
- Full terminal access for running Python scripts
- Direct file editing capabilities
- Git operations for version control
- Can execute all commands in `execution/` directly

---

## Claude-Specific Capabilities

### Artifacts (Claude.ai)
When working in Claude.ai web interface:
- Use artifacts for code previews before writing to files
- Create markdown previews for directive drafts
- Generate diagrams for workflow visualization

### Extended Thinking
For complex orchestration decisions:
- Use extended thinking for multi-step planning
- Analyze trade-offs between approaches
- Debug complex error chains

### Tool Use Patterns
Claude excels at:
- Sequential tool chaining with verification
- Parallel independent operations
- Error recovery with context preservation

---

## Project-Specific Context (Unified Growth AI)

**Owner:** Travis
**Location:** Australia (serving US, UK, AU markets)

### Primary Projects
- **Hypnotherapy Finder** (US directory)
  - Platform: WordPress + GeoDirectory on Cloudways
  - Domain: hypnotherapyfinder.com
  - Phase: 90-day backlink strategy, practitioner acquisition

- **AI Voice Agents (VAPI)**
  - Inbound receptionist
  - Outbound follow-up
  - Reactivation campaigns

- **Lead Generation Systems**
  - B2B scraping and enrichment
  - CRM integration (GoHighLevel, HubSpot)

- **Workflow Automation**
  - n8n workflows
  - Integration development

### Service Packages
- **Target Verticals:** Dental, IT services, professional services
- **Pricing:** $700-$7,000/month packages

---

## Claude Response Preferences

### Style
- Be concise and action-oriented
- Show numbered plans before executing
- Verify outputs before declaring success
- Use Australian English spelling when appropriate for Travis

### Code Generation
- Python 3.10+ syntax
- Type hints where practical
- Logging to `.tmp/logs/`
- CLI interfaces with argparse or click

### Error Handling
- Always capture full stack traces
- Suggest fixes before implementing
- Update directives after resolving issues

---

## Integration with Claude Code

### Recommended Workflow
```bash
# Start Claude Code in workspace
cd agentic-workspace
claude

# Claude Code will automatically read CLAUDE.md and AGENT.md
```

### Using with Projects
If using Claude Projects (claude.ai):
1. Upload `AGENT.md` as primary instruction
2. Upload `CLAUDE.md` as supplementary context
3. Upload relevant directives for the task

---

*This file extends AGENT.md with Claude-specific features*
*Version: 3.0 - Multi-LLM compatible*
