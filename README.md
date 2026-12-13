# Google ADK

A real ADK LlmAgent and runner, driven by a custom BaseLlm offline.

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py          # http://127.0.0.1:8802
pytest -q
```

## What it shows

- LlmAgent with a Python function tool.
- InMemoryRunner and an in-memory session.
- Custom BaseLlm emits a FunctionCall, then text after the tool result.
- The tool actually executes; the call list is asserted.

## Result

| Metric | Value |
|---|---|
| Runner | InMemoryRunner |
| Model | custom BaseLlm |
| Tool | get_exchange_rate |
| Session | in memory |

Part of [AI Portfolio Lab](https://github.com/Irfandroid/ai-portfolio-lab). MIT licensed.
