# Equip Python to Talk with Azure and OpenAI
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv('../.env')  # Load environment variables from .env file
OPENAI_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
deployment_name = "gpt-5-nano-aansh" 
API_KEY = os.getenv("AZURE_OPENAI_API_KEY")

client = OpenAI(
    base_url=OPENAI_endpoint, 
    api_key=API_KEY
)

# print("Printing last response:")
# past_response = client.responses.retrieve("resp_0d1b389ad616da9d006a1e5071fdbc8196859bd357b3cb8ed7")  # Replace with actual response ID if needed
# print(past_response.output_text)
while True:
    user_input = input("Ask a question (or type 'exit' to quit): ")
    if user_input.lower() == 'exit':
        break
    response = client.responses.create(
        model=deployment_name,
        instructions="Always answer in bullet points.", # system 
        # old school {"role: "system", "content": "Always answer in bullet points."} also works, but for that
        # change line 31 to input=[{"role": "system", "content": "Always answer in bullet points."}]
        tools=[
            {
                "type": "web_search_preview"
            }
        ],
        input=user_input 
    )

    print(response.usage)
    print(f"Input Tokens = {response.usage.input_tokens}")
    print(f"Output Tokens = {response.usage.output_tokens}")
    print(f"Total Tokens = {response.usage.total_tokens}")
    print(response.output_text)
    print("== == " * 20)
    #print("Raw response:", response)