from langchain.chat_models import init_chat_model
from os import getenv
from dotenv import load_dotenv

load_dotenv()

# Initialize supervisor model with OpenRouter
supervisor_llm = init_chat_model(
    model="openai/gpt-4o-mini",
    model_provider="openai",
    base_url="https://openrouter.ai/api/v1",
    api_key=getenv("OPENROUTER_API_KEY"),
    temperature=0,
)

# Initialize subagent model with OpenRouter
subagent_llm = init_chat_model(
    model="openai/gpt-4o-mini",
    model_provider="openai",
    base_url="https://openrouter.ai/api/v1",
    api_key=getenv("OPENROUTER_API_KEY"),
    temperature=0.1,
)

# Config
SLACK_WEBHOOK = getenv("SLACK_WEBHOOK_URL")
GITHUB_TOKEN = getenv("GITHUB_TOKEN")
DATADOG_API_KEY = getenv("DATADOG_API_KEY")
