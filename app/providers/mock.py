from app.providers.base import ChatRequest, ChatResult, Provider, ProviderError


class MockProvider(Provider):
    name = "mock"

    def __init__(self, fail: bool = False):
        self.fail = fail

    async def complete(self, request: ChatRequest) -> ChatResult:
        if self.fail:
            raise ProviderError("mock provider unavailable", retryable=True)

        words = f"Mock reply to: {request.messages[-1].content}".split()
        kept = words[: request.max_tokens]
        return ChatResult(
            content=" ".join(kept),
            model=request.model,
            input_tokens=sum(len(m.content.split()) for m in request.messages),
            output_tokens=len(kept),
            finish_reason="length" if len(kept) < len(words) else "stop",
        )