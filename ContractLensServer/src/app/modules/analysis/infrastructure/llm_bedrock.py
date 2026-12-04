import asyncio
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from app.modules.analysis.infrastructure.llm_structured import StructuredLLMGateway
from app.shared.errors import ExternalServiceError


class BedrockLLMGateway(StructuredLLMGateway):
    """Usa a Converse API do Amazon Bedrock (credenciais AWS padrão do ambiente)."""

    def __init__(
        self, *, region: str, model_id: str, max_tokens: int, client: Any | None = None
    ) -> None:
        self._client = client or boto3.client("bedrock-runtime", region_name=region)
        self._model_id = model_id
        self._max_tokens = max_tokens

    async def _complete(self, *, system: str, user: str) -> str:
        def call() -> str:
            response = self._client.converse(
                modelId=self._model_id,
                system=[{"text": system}],
                messages=[{"role": "user", "content": [{"text": user}]}],
                inferenceConfig={"maxTokens": self._max_tokens, "temperature": 0},
            )
            blocks = response["output"]["message"]["content"]
            return "".join(block.get("text", "") for block in blocks)

        try:
            return await asyncio.to_thread(call)
        except (BotoCoreError, ClientError) as exc:
            raise ExternalServiceError("Falha ao consultar o Amazon Bedrock.") from exc
