"""Google ADK agent with a custom BaseLlm, so it runs offline.

Run: python app.py  ->  http://127.0.0.1:8802
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

import ui  # noqa: E402
import weblab  # noqa: E402
from rate_agent import CALLS, ask  # noqa: E402

REPO = "https://github.com/Irfandroid/ai-lab-google-adk"


async def handler(values: dict) -> dict:
    question = values["question"].strip()
    if len(question) < 3:
        raise ValueError("Ask a question first.")
    CALLS.clear()
    answer = await ask(question)
    tools = " ".join(ui.badge(f"tool · {name}", "neutral") for name in CALLS)
    return {
        "result": f'<p>{tools}</p><p style="margin:10px 0 0;font-size:16px">{ui.esc(answer)}</p>',
        "note": "ADK normally calls Gemini. Here a scripted BaseLlm emits a FunctionCall first and a text response after the tool result.",
    }


app: FastAPI = weblab.build_app(
    number="12", level="Advanced", title="Google ADK",
    summary="A real ADK LlmAgent with an in-memory runner and a function tool. The model is a custom BaseLlm, which is how this agent is tested without a Gemini key.",
    stack=["google-adk", "BaseLlm", "function tool"],
    repo=REPO,
    fields=[{"name": "question", "label": "Question", "type": "textarea", "rows": 3,
             "value": "What is the USD rate in rupiah?"}],
    handler=handler,
    evidence=[("Runner", "InMemoryRunner"), ("Model", "custom BaseLlm"), ("Tool", "get_exchange_rate"), ("Session", "in memory")],
    note="The function tool executes and the test asserts the call list. Swap the BaseLlm for Gemini and the runner stays unchanged.",
    action="Ask ADK agent", port=8802,
)

if __name__ == "__main__":
    weblab.serve(app, 8802)
