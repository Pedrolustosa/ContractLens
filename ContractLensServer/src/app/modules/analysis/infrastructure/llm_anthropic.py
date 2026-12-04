import anthropic
from anthropic.types import TextBlock

from app.modules.analysis.infrastructure.llm_structured import StructuredLLMGateway
from app.shared.errors import ExternalServiceError


class AnthropicLLMGateway(StructuredLLMGateway):
    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        max_tokens: int,
        client: anthropic.AsyncAnthropic | None = None,
    ) -> None:
        self._client = client or anthropic.AsyncAnthropic(api_key=api_key)
        self._model = model
        self._max_tokens = max_tokens

    async def _complete(self, *, system: str, user: str) -> str:
        try:
            message = await self._client.messages.create(
                model=self._model,
                max_tokens=self._max_tokens,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
        except anthropic.APIError as exc:
            raise ExternalServiceError("Falha ao consultar a API da Anthropic.") from exc
        return "".join(block.text for block in message.content if isinstance(block, TextBlock))
