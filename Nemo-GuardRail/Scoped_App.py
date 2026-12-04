import asyncio
import logging
import os

from dotenv import load_dotenv
from nemoguardrails import Guardrails, RailsConfig
from nemoguardrails.rails.llm.options import RailStatus
from openai import OpenAI

logging.basicConfig(
    filename="Nemo_App.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    encoding="utf-8",
)
logger = logging.getLogger(__name__)

load_dotenv()

OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_MODEL")  # xAI model hosted via endpoint
API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
NEMO_CONFIG_FILE = r"C:\Users\Ananay.Ojha\Downloads\self-guardrail\config\config.yml"

client = OpenAI(
    base_url=OPENAI_ENDPOINT,
    api_key=API_KEY,
)

def create_rails(config_path: str = "path/to/config") -> Guardrails:
    config = RailsConfig.from_path(config_path)
    return Guardrails(config, use_iorails=True)


async def check_message(rails: Guardrails, query: str):
    return await rails.check_async(
        messages=[{"role": "user", "content": query}]
    )


def run_agent(user_input: str, previous_response_id: str | None = None) -> str:
    request_args = {
        "model": DEPLOYMENT_NAME,
        "instructions": (
            "Your name is Nandu. You are a research expert AI agent with a "
            "playful tone. Use the web search tool to browse the internet"
        ),
        "tools": [{"type": "web_search_preview"}],
        "reasoning": {"effort": "low", "summary": "auto"},
        "input": user_input,
    }

    if previous_response_id:
        request_args["previous_response_id"] = previous_response_id

    response = client.responses.create(**request_args)

    input_tokens = response.usage.input_tokens
    output_tokens = response.usage.output_tokens
    total_tokens = response.usage.total_tokens

    print(f"\nAssistant:\n{response.output_text}")
    print("\nLOGS:\n")
    print(f"Input Tokens = {input_tokens}")
    print(f"Output Tokens = {output_tokens}")
    print(f"Total Tokens = {total_tokens}")
    print("== == " * 20)
    print(f"\n[response_id={response.id}]")

    logger.info(
        "response_id=%s | input_tokens=%s | output_tokens=%s | "
        "total_tokens=%s | output_text=%r",
        response.id,
        input_tokens,
        output_tokens,
        total_tokens,
        response.output_text,
    )

    return response.id


async def chat_loop() -> None:
    rails = create_rails(NEMO_CONFIG_FILE)
    previous_response_id: str | None = None

    while True:
        user_input = input("Ask a question (or type 'exit' to quit): ").strip()
        if user_input.lower() == "exit":
            break

        result = await check_message(rails, user_input)

        if result.status == RailStatus.BLOCKED:
            print(f"Blocked by rail: {result.rail}")
            continue

        message_to_send = user_input
        if result.status == RailStatus.MODIFIED and getattr(result, "content", None):
            print(f"Content was modified: {result.content}")
            message_to_send = result.content
        else:
            print("Message passed all checks.")

        previous_response_id = run_agent(message_to_send, previous_response_id)


if __name__ == "__main__":
    asyncio.run(chat_loop())