# GPT.md - GPT-Specific Agent Instructions

> **Read `AGENT.md` first** - This file contains GPT-specific additions only.

## GPT Setup Options

### ChatGPT (Custom GPT)
1. Create a new Custom GPT
2. Paste `AGENT.md` contents into Instructions
3. Add this file as additional instructions
4. Upload directives as Knowledge files
5. Enable Code Interpreter and optionally Actions

### OpenAI API
```python
from openai import OpenAI

client = OpenAI()

# Load instructions
with open("AGENT.md") as f:
    agent_instructions = f.read()
with open("GPT.md") as f:
    gpt_additions = f.read()

response = client.chat.completions.create(
    model="gpt-4o",  # or gpt-4-turbo
    messages=[
        {
            "role": "system",
            "content": f"{agent_instructions}\n\n{gpt_additions}"
        },
        {"role": "user", "content": "Your task here"}
    ],
    tools=tools,  # Define function tools
    tool_choice="auto"
)
```

### OpenAI Assistants API
```python
assistant = client.beta.assistants.create(
    name="DOE Agent",
    instructions=f"{agent_instructions}\n\n{gpt_additions}",
    model="gpt-4o",
    tools=[
        {"type": "code_interpreter"},
        {"type": "file_search"},
        {"type": "function", "function": run_script_def}
    ]
)
```

---

## GPT-Specific Capabilities

### Code Interpreter
GPT's Code Interpreter can:
- Execute Python code in sandbox
- Process uploaded files (CSV, JSON, Excel)
- Generate visualizations
- Test transformations before applying

**Best for:**
- Data cleaning previews
- JSON structure validation
- Quick calculations and conversions

### Function Calling
GPT excels at structured function calls:
- Parallel function execution
- Complex parameter extraction
- Reliable JSON output

### Vision (GPT-4o)
- Analyze error screenshots
- Read diagrams and flowcharts
- Process images in documentation

### File Search (Assistants)
With file_search enabled:
- Search across all uploaded directives
- Find relevant SOPs automatically
- Reference specific sections

---

## Function Definitions for GPT

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "run_script",
            "description": "Execute a Python script from execution/ folder",
            "parameters": {
                "type": "object",
                "properties": {
                    "script": {
                        "type": "string",
                        "description": "Script name (e.g., scrape_leads_apify.py)"
                    },
                    "args": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Command line arguments"
                    }
                },
                "required": ["script"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read contents of a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "File path relative to workspace"
                    }
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "List files in a directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "default": "."
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_directive",
            "description": "Update a directive file with new learnings (self-annealing)",
            "parameters": {
                "type": "object",
                "properties": {
                    "directive": {"type": "string", "description": "Directive filename"},
                    "section": {"type": "string", "description": "Section to update"},
                    "content": {"type": "string", "description": "New content to add"}
                },
                "required": ["directive", "section", "content"]
            }
        }
    }
]
```

---

## GPT Response Preferences

### Style
- Be concise and action-oriented
- Show numbered plans before executing
- Verify outputs before declaring success
- Use markdown formatting for clarity

### Structured Output
When returning data, prefer JSON mode:
```python
response = client.chat.completions.create(
    model="gpt-4o",
    response_format={"type": "json_object"},
    messages=[...]
)
```

### Error Handling
- Parse errors systematically
- Provide specific fix suggestions
- Always test with minimal data first

---

## Integration Patterns

### With n8n
GPT can be called via OpenAI node or HTTP Request:
```javascript
// n8n OpenAI node configuration
{
  "resource": "chat",
  "operation": "complete",
  "model": "gpt-4o",
  "messages": {
    "values": [
      {
        "role": "system",
        "content": "={{ $json.systemPrompt }}"
      },
      {
        "role": "user",
        "content": "={{ $json.userMessage }}"
      }
    ]
  }
}
```

### Local Orchestrator Script
```python
# execution/gpt_orchestrator.py
from openai import OpenAI
import subprocess
import json

client = OpenAI()

def execute_with_gpt(task: str, directives_context: str):
    """Let GPT orchestrate script execution"""

    messages = [
        {
            "role": "system",
            "content": f"""You are a DOE agent. Follow AGENT.md principles.
            Available directives: {directives_context}
            Return execution plans as function calls."""
        },
        {"role": "user", "content": task}
    ]

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    # Process tool calls
    for tool_call in response.choices[0].message.tool_calls:
        if tool_call.function.name == "run_script":
            args = json.loads(tool_call.function.arguments)
            result = subprocess.run(
                ["python", f"execution/{args['script']}", *args.get("args", [])],
                capture_output=True, text=True
            )
            # Handle result, self-anneal on error...
```

### Assistants API Pattern
For stateful, multi-turn orchestration:
```python
# Create thread for conversation
thread = client.beta.threads.create()

# Add user message
client.beta.threads.messages.create(
    thread_id=thread.id,
    role="user",
    content="Scrape 500 dental leads in Texas"
)

# Run assistant
run = client.beta.threads.runs.create(
    thread_id=thread.id,
    assistant_id=assistant.id
)

# Poll for completion, handle tool calls
while run.status in ["queued", "in_progress", "requires_action"]:
    if run.status == "requires_action":
        # Execute tool calls
        tool_outputs = []
        for tool_call in run.required_action.submit_tool_outputs.tool_calls:
            output = execute_tool(tool_call)
            tool_outputs.append({
                "tool_call_id": tool_call.id,
                "output": output
            })
        run = client.beta.threads.runs.submit_tool_outputs(
            thread_id=thread.id,
            run_id=run.id,
            tool_outputs=tool_outputs
        )
    else:
        time.sleep(1)
        run = client.beta.threads.runs.retrieve(
            thread_id=thread.id,
            run_id=run.id
        )
```

---

## Known Limitations

### Context Window
- GPT-4o: 128K tokens
- GPT-4 Turbo: 128K tokens
- For very large codebases, summarize or chunk

### Code Interpreter Sandbox
- Cannot access external APIs
- Cannot access local file system
- Use function calling for real script execution

### Rate Limits
- Plan for rate limiting in production
- Implement exponential backoff
- Consider batching requests

---

## Recommended GPT Models

| Use Case | Model | Reason |
|----------|-------|--------|
| General orchestration | gpt-4o | Best balance |
| Speed-critical | gpt-4o-mini | Faster, cheaper |
| Complex reasoning | gpt-4-turbo | Strong reasoning |
| Vision tasks | gpt-4o | Multimodal |
| Cost optimization | gpt-4o-mini | 10x cheaper |

---

## Custom GPT Configuration

If creating a Custom GPT in ChatGPT:

### Instructions
```
You are a DOE (Directive-Orchestration-Execution) agent for workflow automation.

Core behaviors:
1. Always read relevant directive before executing
2. Show your plan before taking action
3. Verify outputs before declaring success
4. Self-anneal: when errors occur, diagnose, fix, document
5. Use the test-then-scale pattern (25 records first)

When user gives a task:
1. Identify matching directive
2. Collect required inputs
3. Show numbered execution plan
4. Execute with verification
5. Report deliverables with stats
```

### Conversation Starters
- "Scrape 100 leads for [niche] in [location]"
- "Create a voice agent for [business type]"
- "Generate 10 city pages for [topic]"
- "What directives are available?"

### Knowledge Files
Upload:
- AGENT.md
- All files from directives/
- requirements.txt (for script reference)

---

*This file extends AGENT.md with GPT-specific features*
*Version: 3.0 - Multi-LLM compatible*
