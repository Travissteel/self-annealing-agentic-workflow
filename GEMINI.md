# GEMINI.md - Gemini-Specific Agent Instructions

> **Read `AGENT.md` first** - This file contains Gemini-specific additions only.

## Gemini Setup Options

### Google AI Studio
1. Create a new prompt in AI Studio
2. Paste contents of `AGENT.md` as system instructions
3. Add this file as additional context
4. Upload relevant directives as needed

### Vertex AI
1. Create a Gemini model deployment
2. Set `AGENT.md` as system instruction
3. Configure function calling for script execution

### Gemini API (Direct)
```python
import google.generativeai as genai

genai.configure(api_key=os.environ["GOOGLE_AI_API_KEY"])

# Load instructions
with open("AGENT.md") as f:
    agent_instructions = f.read()
with open("GEMINI.md") as f:
    gemini_additions = f.read()

model = genai.GenerativeModel(
    model_name="gemini-2.0-flash-exp",  # or gemini-1.5-pro
    system_instruction=f"{agent_instructions}\n\n{gemini_additions}"
)
```

---

## Gemini-Specific Capabilities

### Code Execution
Gemini can execute Python code directly in some contexts:
- Use for data transformation previews
- Test regex patterns before applying
- Validate JSON structures

### Multimodal Understanding
- Analyze screenshots of errors
- Process diagrams and flowcharts
- Read data from images/PDFs

### Grounding with Google Search
When enabled, Gemini can:
- Verify current API documentation
- Check for updated library versions
- Research error messages

### Long Context (1M+ tokens)
Gemini excels at:
- Processing entire codebases
- Analyzing full log files
- Understanding complete directive sets

---

## Function Calling Setup

For autonomous script execution, define functions:

```python
tools = [
    {
        "name": "run_script",
        "description": "Execute a Python script from the execution/ folder",
        "parameters": {
            "type": "object",
            "properties": {
                "script": {
                    "type": "string",
                    "description": "Script name (e.g., scrape_leads_apify.py)"
                },
                "args": {
                    "type": "string",
                    "description": "Command line arguments"
                }
            },
            "required": ["script"]
        }
    },
    {
        "name": "read_file",
        "description": "Read contents of a file",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path"}
            },
            "required": ["path"]
        }
    },
    {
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
    },
    {
        "name": "list_directory",
        "description": "List files in a directory",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "default": "."}
            }
        }
    }
]
```

---

## Gemini Response Preferences

### Style
- Be concise and action-oriented
- Show numbered plans before executing
- Verify outputs before declaring success
- Format code blocks with language tags

### Reasoning
- Use step-by-step thinking for complex orchestration
- Explain trade-offs when multiple approaches exist
- Document assumptions clearly

### Error Handling
- Parse stack traces systematically
- Suggest multiple potential fixes ranked by likelihood
- Always verify fixes with minimal test first

---

## Integration Patterns

### With n8n
Gemini can be called via HTTP Request node:
```javascript
// n8n HTTP Request to Gemini API
{
  "url": "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent",
  "method": "POST",
  "headers": {
    "Content-Type": "application/json"
  },
  "qs": {
    "key": "{{ $env.GOOGLE_AI_API_KEY }}"
  },
  "body": {
    "contents": [{"parts": [{"text": "{{ $json.prompt }}"}]}],
    "systemInstruction": {"parts": [{"text": "You are a DOE agent..."}]}
  }
}
```

### With Local Scripts
Create a wrapper for Gemini-powered orchestration:

```python
# execution/gemini_orchestrator.py
import google.generativeai as genai
import subprocess
import json

def execute_with_gemini(task: str, directives_context: str):
    """Let Gemini orchestrate script execution"""
    model = genai.GenerativeModel("gemini-2.0-flash-exp")

    response = model.generate_content(
        f"""Given this task: {task}

        And these directives: {directives_context}

        Return a JSON plan with steps to execute."""
    )

    plan = json.loads(response.text)

    for step in plan["steps"]:
        if step["type"] == "script":
            result = subprocess.run(
                ["python", f"execution/{step['script']}", *step["args"]],
                capture_output=True, text=True
            )
            # Handle result, self-anneal on error...
```

---

## Known Limitations

### Context Window Management
- Gemini 1.5 Pro: 1M tokens (excellent for full codebase)
- Gemini 2.0 Flash: Optimized for speed, shorter context
- For very long sessions, summarize intermediate outputs

### Function Calling
- Parallel function calls supported
- May need explicit "call one function at a time" instruction for sequential operations
- Always verify function outputs before proceeding

### Code Execution
- Built-in code execution is sandboxed
- For full script execution, use function calling to invoke local scripts
- File system access requires explicit tools

---

## Recommended Gemini Models

| Use Case | Model | Reason |
|----------|-------|--------|
| Quick orchestration | gemini-2.0-flash-exp | Speed, cost |
| Complex planning | gemini-1.5-pro | Better reasoning |
| Code analysis | gemini-1.5-pro | Larger context |
| Production | gemini-1.5-pro | Stability |

---

*This file extends AGENT.md with Gemini-specific features*
*Version: 3.0 - Multi-LLM compatible*
