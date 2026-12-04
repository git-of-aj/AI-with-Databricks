from openai import OpenAI
import os
from dotenv import load_dotenv
import logging

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    encoding="utf-8",
)
logger = logging.getLogger(__name__)

load_dotenv()

OPENAI_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
deployment_name = os.getenv("AZURE_OPENAI_MODEL")  # which is from xAI not rlated to OPENAI
API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
print(OPENAI_endpoint)

client = OpenAI(
    base_url=OPENAI_endpoint,
    api_key=API_KEY
)

previous_response_id = None

while True:
    user_input = input("Ask a question (or type 'exit' to quit): ")

    if user_input.lower() == "exit":
        break

    request_args = {
        "model": deployment_name,
        "instructions": "Your Name is Nandu, you are a research expert AI agent with playful tone. You can use wesearch tool to browse internet and answer when needed.",
        "tools": [
            {
                "type": "web_search_preview"
            }
        ],
        "reasoning":{"effort": "low", "summary": "auto"},
        "input": user_input,

    }

    # Continue the conversation from the previous response
    if previous_response_id:
        request_args["previous_response_id"] = previous_response_id

    response = client.responses.create(**request_args)
# streaming response
    stream_response = client.responses.create(**request_args,stream=True)
    for chunk in stream_response:
        if chunk.type == "response.output_text.delta":
            print("------------------ Streaming Response Chunk ------------------")
            print(chunk.delta, end="", flush=True)
            print("------------------ Streaming Response Chunk ------------------")

    print("\nAssistant:")

    print(response.output_text)
    print("\n LOGS: \n")
    print(f"Input Tokens = {response.usage.input_tokens}")
    print(f"Output Tokens = {response.usage.output_tokens}")
    print(f"Total Tokens = {response.usage.total_tokens}")
    print("== == " * 20)

    # Save response ID for the next turn
    previous_response_id = response.id

    # Optional: show the ID being used
    print(f"\n[response_id={response.id}]")

    log_entry = (
        f"response_id={response.id} | "
        f"input_tokens={response.usage.input_tokens} | "
        f"output_tokens={response.usage.output_tokens} | "
        f"total_tokens={response.usage.total_tokens} | "
        f"output_text={response.output_text!r}"
    )
    logger.info(log_entry)