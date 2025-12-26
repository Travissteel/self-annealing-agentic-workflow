# DOE Agentic Workspace

A **self-annealing agentic workflow** framework that works with **Claude, GPT, and Gemini**.

## What is DOE?

**DOE (Directive-Orchestration-Execution)** is an architecture pattern for AI agents:

- **Directives** (D) - SOPs in Markdown that define what to do
- **Orchestration** (O) - The AI agent that decides how to execute
- **Execution** (E) - Python scripts and APIs that do the work

### Self-Annealing

The key innovation: **the system improves itself when errors occur**.

```
Error → Pause → Diagnose → Fix Script → Test → Update Directive → Re-run
```

Every failure adds knowledge to the system. Errors aren't just fixed—they're captured as documentation improvements.

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/doe-agentic-workspace.git
cd doe-agentic-workspace
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 4. Choose Your LLM

| LLM | Instructions File | Setup Guide |
|-----|------------------|-------------|
| Claude | `CLAUDE.md` | Use Claude Code CLI or Claude Desktop |
| GPT | `GPT.md` | Custom GPT or OpenAI API |
| Gemini | `GEMINI.md` | AI Studio or Vertex AI |

All LLMs read `AGENT.md` as the core instructions, with model-specific additions in their respective files.

## Repository Structure

```
doe-agentic-workspace/
├── AGENT.md               # Universal agent instructions
├── CLAUDE.md              # Claude-specific additions
├── GPT.md                 # GPT-specific additions
├── GEMINI.md              # Gemini-specific additions
├── README.md              # This file
├── directives/            # SOPs (Standard Operating Procedures)
│   ├── _directive_template.md
│   ├── lead_generation.md
│   ├── vapi_voice_agent.md
│   ├── content_creation.md
│   ├── n8n_workflow_automation.md
│   ├── wordpress_management.md
│   └── directory_scraper.md
├── execution/             # Python scripts
│   ├── scrape_leads_apify.py
│   ├── enrich_emails.py
│   ├── google_sheets_manager.py
│   └── wp_rest_client.py
├── .tmp/                  # Intermediate outputs (safe to delete)
├── .env.example           # Environment template
└── requirements.txt       # Python dependencies
```

## How It Works

### 1. User Request
```
"Scrape me 500 dental practice owners in Texas with emails"
```

### 2. Agent Maps to Directive
The agent finds `directives/lead_generation.md` and reads the SOP.

### 3. Agent Creates Plan
```
1. Test scrape: 25 leads via Google Maps
2. Evaluate: ≥80% relevance check
3. Full scrape: ~600 to get 500 after dedup
4. Enrich emails: AnyMailFinder batch
5. Export to Google Sheet
```

### 4. Agent Executes
Runs scripts from `execution/` with appropriate arguments.

### 5. Self-Annealing (if needed)
If errors occur, the agent:
- Captures the error
- Diagnoses root cause
- Fixes the script
- Updates the directive
- Re-runs successfully

## Available Directives

| Directive | Purpose |
|-----------|---------|
| `lead_generation.md` | B2B lead scraping and enrichment |
| `vapi_voice_agent.md` | AI voice agent creation (VAPI) |
| `content_creation.md` | SEO content at scale |
| `n8n_workflow_automation.md` | Workflow automation |
| `wordpress_management.md` | WordPress REST API operations |
| `directory_scraper.md` | Practitioner data scraping |

## Core Principles

### 1. Never Do Everything Yourself
The agent uses directives for rules, scripts for deterministic work, and itself as glue.

### 2. Deliverables vs Intermediates
- **Deliverables** go to cloud (Google Sheets, WordPress, Airtable)
- **Intermediates** stay local in `.tmp/` (always deletable)

### 3. Test-Then-Scale
Always test with 25 records before running full batches.

### 4. Self-Annealing Loop
Every error improves the system through documentation updates.

## Using with Different LLMs

### Claude (Recommended)

**Claude Code CLI:**
```bash
cd doe-agentic-workspace
claude
# Claude automatically reads CLAUDE.md
```

**Claude Desktop:**
- Add files to Project Knowledge
- Or use MCP filesystem server

### GPT

**Custom GPT:**
1. Create new Custom GPT
2. Paste `AGENT.md` + `GPT.md` as instructions
3. Upload directives as Knowledge
4. Enable Code Interpreter

**API:**
```python
from openai import OpenAI
client = OpenAI()
# See GPT.md for full implementation
```

### Gemini

**AI Studio:**
1. Create new prompt
2. Set `AGENT.md` + `GEMINI.md` as system instructions
3. Configure function calling

**API:**
```python
import google.generativeai as genai
# See GEMINI.md for full implementation
```

## Creating New Directives

Use the template:
```bash
cp directives/_directive_template.md directives/your_new_workflow.md
```

Fill in:
- **Goal** - Business outcome
- **Inputs** - Required/optional parameters
- **Tools & Scripts** - What to call
- **Process** - Step-by-step procedure
- **Outputs** - Deliverables and intermediates
- **Edge Cases** - What can go wrong
- **Error Handling** - Self-annealing notes

## API Keys Required

See `.env.example` for full list. Common ones:

| Service | Variable | Used For |
|---------|----------|----------|
| Anthropic | `ANTHROPIC_API_KEY` | Claude API |
| OpenAI | `OPENAI_API_KEY` | GPT API |
| Google | `GOOGLE_AI_API_KEY` | Gemini API |
| Apify | `APIFY_API_TOKEN` | Web scraping |
| AnyMailFinder | `ANYMAILFINDER_API_KEY` | Email enrichment |

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add/improve directives or scripts
4. Submit a pull request

When adding new directives, include:
- Clear goal statement
- Complete input/output specifications
- Error handling section
- At least one example workflow

## License

MIT License - See LICENSE file

## Credits

Built by [Travis](https://github.com/yourusername) for [Unified Growth AI](https://unifiedgrowth.ai)

---

**Key Insight:** The DOE pattern separates *what* (directives) from *how* (orchestration) from *doing* (execution). This makes workflows portable across LLMs and self-improving through the annealing loop.
