import time
import uuid

from fastapi import APIRouter, HTTPException

from app.providers.base import ChatRequest, ProviderError
from app.services.router import resolve

router = APIRouter(prefix="/v1", tags=["chat"])


class CompletionRequest(ChatRequest):
    stream: bool = False


@router.post("/chat/completions")
async def chat_completions(body: CompletionRequest) -> dict:
    if body.stream:
        raise HTTPException(400, "Streaming is not supported yet")

    route = resolve(body.model)
    if route is None:
        raise HTTPException(404, f"Unknown model: {body.model}")
    provider, model = route

    request = ChatRequest(**body.model_dump(exclude={"stream", "model"}), model=model)
    try:
        result = await provider.complete(request)
    except ProviderError as error:
        status = 503 if error.retryable else 502
        raise HTTPException(status, "The model provider request failed") from error

    return {
        "id": f"chatcmpl-{uuid.uuid4().hex}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": body.model,
        "choices": [{
            "index": 0,
            "message": {"role": "assistant", "content": result.content},
            "finish_reason": result.finish_reason,
        }],
        "usage": {
            "prompt_tokens": result.input_tokens,
            "completion_tokens": result.output_tokens,
            "total_tokens": result.input_tokens + result.output_tokens,
        },
    }