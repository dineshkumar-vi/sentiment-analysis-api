from functools import cache
from typing import TypeAlias

from langchain_anthropic import ChatAnthropic

from langchain_openai import ChatOpenAI

from src.fnma_sentiment_analysis.LanguageModels import bootstrap
from src.fnma_sentiment_analysis.Data.model import (
    AllModelEnum,
    AWSModelName,
    OllamaModelName,
    OpenAIModelName,
)

_MODEL_TABLE = {
    OpenAIModelName.GPT_4O_MINI: "gpt-4o-mini",
    OpenAIModelName.GPT_4O: "gpt-4o",
    AWSModelName.BEDROCK_HAIKU: "anthropic.claude-3-5-haiku-20241022-v1:0",
    OllamaModelName.OLLAMA_GENERIC: "ollama",
}

ModelT: TypeAlias = (
   ChatOpenAI
)


@cache
def get_model(model_name: AllModelEnum, /) -> ModelT:
    # NOTE: models with streaming=True will send tokens as they are generated
    # if the /stream endpoint is called with stream_tokens=True (the default)
    api_key = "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"
    return ChatOpenAI(model='gpt-5.2', streaming=True ,api_key=api_key)

