import pytest

from rate_agent import CALLS, ask, get_exchange_rate


@pytest.mark.asyncio
async def test_adk_agent_calls_the_function_tool():
    CALLS.clear()
    answer = await ask("What is the USD rate in rupiah?")
    assert "16,250" in answer
    assert CALLS == ["USD"]


def test_tool_rejects_unknown_currency():
    assert "error" in get_exchange_rate("XXX")
