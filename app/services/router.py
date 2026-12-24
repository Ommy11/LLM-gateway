from app.providers.base import Provider
from app.providers.mock import MockProvider

PROVIDERS: dict[str, Provider] = {"mock": MockProvider()}

# alias -> (provider name, provider model)
MODEL_ALIASES = {"fast": ("mock", "mock-1")}


def resolve(alias: str) -> tuple[Provider, str] | None:
    route = MODEL_ALIASES.get(alias)
    if route is None:
        return None
    provider_name, model = route
    return PROVIDERS[provider_name], model