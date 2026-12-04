from app.config import Settings
from app.modules.analysis.application.llm_retry import RetryingLLMGateway
from app.modules.analysis.application.ports import LLMGateway
from app.modules.analysis.infrastructure.llm_anthropic import AnthropicLLMGateway
from app.modules.analysis.infrastructure.llm_bedrock import BedrockLLMGateway
from app.modules.analysis.infrastructure.llm_fake import FakeLLMGateway


def build_llm_gateway(settings: Settings) -> LLMGateway:
    """Escolhe o adapter pelo `.env` (`LLM_PROVIDER`) e aplica retentativas limitadas."""
    gateway: LLMGateway
    match settings.llm_provider:
        case "anthropic":
            if settings.anthropic_api_key is None:
                raise ValueError("ANTHROPIC_API_KEY é obrigatório com LLM_PROVIDER=anthropic.")
            gateway = AnthropicLLMGateway(
                api_key=settings.anthropic_api_key.get_secret_value(),
                model=settings.anthropic_model,
                max_tokens=settings.llm_max_output_tokens,
            )
        case "bedrock":
            gateway = BedrockLLMGateway(
                region=settings.bedrock_region,
                model_id=settings.bedrock_model_id,
                max_tokens=settings.llm_max_output_tokens,
            )
        case _:
            gateway = FakeLLMGateway()
    return RetryingLLMGateway(gateway, settings.llm_max_retries)
