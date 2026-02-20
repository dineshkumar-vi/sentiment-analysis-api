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
    return ChatOpenAI(model='gpt-4o', temperature=0.5, streaming=True ,api_key=api_key)

