import asyncio

import pytest

from app.providers.base import ChatRequest, ProviderError
from app.providers.mock import MockProvider


def make_request(**extra):
    return ChatRequest(
        model="mock-1",
        messages=[{"role": "user", "content": "hello there"}],
        **extra,
    )


def test_reply_and_tokens():
    result = asyncio.run(MockProvider().complete(make_request()))
    assert result.content == "Mock reply to: hello there"
    assert (result.input_tokens, result.output_tokens) == (2, 5)


def test_max_tokens_truncates():
    result = asyncio.run(MockProvider().complete(make_request(max_tokens=2)))
    assert result.finish_reason == "length"


def test_failure_is_retryable():
    with pytest.raises(ProviderError) as error:
        asyncio.run(MockProvider(fail=True).complete(make_request()))
    assert error.value.retryable