"""Google ADK with a custom scripted LLM, so the agent runs offline."""

from __future__ import annotations

from collections.abc import AsyncGenerator

from google.adk.agents import LlmAgent
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types

CALLS: list[str] = []


def get_exchange_rate(currency: str) -> dict:
    """Return the IDR rate for a currency.

    Args:
        currency: Three-letter currency code.
    """
    CALLS.append(currency)
    rates = {"USD": 16250.0, "EUR": 17600.0, "SGD": 12100.0}
    code = currency.upper().strip()
    if code not in rates:
        return {"error": f"unsupported currency: {code}"}
    return {"currency": code, "idr": rates[code]}


class ScriptedLlm(BaseLlm):
    """Calls the rate tool once, then answers from the tool response."""

    model: str = "labkit-scripted"

    async def generate_content_async(
        self, llm_request: LlmRequest, stream: bool = False
    ) -> AsyncGenerator[LlmResponse, None]:
        saw_tool_result = any(
            part.function_response
            for content in (llm_request.contents or [])
            for part in (content.parts or [])
        )
        if saw_tool_result:
            text = "USD is 16,250 IDR according to the sample rate table."
            yield LlmResponse(content=types.Content(role="model", parts=[types.Part(text=text)]))
            return
        call = types.Part(function_call=types.FunctionCall(
            name="get_exchange_rate", args={"currency": "USD"}))
        yield LlmResponse(content=types.Content(role="model", parts=[call]))


def build_runner() -> InMemoryRunner:
    agent = LlmAgent(
        name="rate_desk",
        model=ScriptedLlm(),
        instruction="Use the exchange-rate tool. Quote the number it returns.",
        tools=[get_exchange_rate],
    )
    return InMemoryRunner(agent=agent, app_name="lab")


async def ask(question: str) -> str:
    runner = build_runner()
    session = await runner.session_service.create_session(app_name="lab", user_id="tester")
    message = types.Content(role="user", parts=[types.Part(text=question)])
    final = ""
    async for event in runner.run_async(user_id="tester", session_id=session.id,
                                        new_message=message):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    final = part.text
    return final
