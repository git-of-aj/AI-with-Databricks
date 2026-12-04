import os
import asyncio
from dotenv import load_dotenv
from nemoguardrails import Guardrails, RailsConfig

# Load environment variables
load_dotenv("../.env")

# Validate required environment variables
API_KEY = os.getenv("AZURE_OPENAI_API_KEY")

if not API_KEY:
    raise ValueError(
        "AZURE_OPENAI_API_KEY is missing from your .env file"
    )

# Load NeMo Guardrails configuration
config = RailsConfig.from_path("./config")


async def chatbot():

    print("NeMo Guardrails + Azure OpenAI Chatbot")
    print("Type 'exit' to quit.\n")

    # Initialize Guardrails and manage its lifecycle
    async with Guardrails(config) as rails:

        while True:

            user_input = input(
                "Ask a question (or type 'exit' to quit): "
            ).strip()

            if user_input.lower() == "exit":
                print("Goodbye!")
                break

            if not user_input:
                continue

            try:
                # Generate response through NeMo Guardrails
                result = await rails.generate_async(
                    messages=[
                        {
                            "role": "user",
                            "content": user_input
                        }
                    ],
                    options={
                        "log": {
                            "activated_rails": True
                        }
                    }
                )

                # Extract chatbot response
                answer = result.response[0]["content"]

                print("\nChatbot:")
                print(answer)

                # Print reasoning content if available
                if result.reasoning_content:
                    print("\nReasoning:")
                    print(result.reasoning_content)

                # Print activated guardrails
                if result.log:
                    print("\nActivated Rails:")
                    result.log.print_summary()

                print("\n" + "-" * 60 + "\n")

            except Exception as e:
                print(f"\nError: {e}\n")


if __name__ == "__main__":
    asyncio.run(chatbot())
