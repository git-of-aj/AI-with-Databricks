## AI GuardRails:
- In the context of AI guardrails, RAIL stands for Reliable AI Markup Language
- It is an XML-based, human-readable file format (.rail) introduced by the open-source Guardrails - AI framework to enforce rules on Large Language Model (LLM) outputs. A RAIL specification defines three core things for an AI response

## Nemo Guardrails:
> FLOW: App ==> NeMO ==> LLM and returns either an approved response or a configured safe alternative.
- The Logs shows token use comparison of same model same instruction same quetion, with vs without NeMO:
```txt
Hi 
What is Ec2 instance
Tell me a joke
What is ACI in azure
check internet and tell me usd to inr exchange prices
```
**TYPES OF RAILS in NEMO**:

1. Input rails inspect the user message before the application LLM is called. These rails can allow, alter, or reject the message.
2. Retrieval rails run when the configuration uses a knowledge base or retrieved context. These rails can filter or transform retrieved chunks before they enter the prompt.
3. Dialog rails use Colang flows and runtime events to guide the conversation, choose the next step, or decide whether the bot should respond or execute an action.
4. Execution rails validate and control custom actions or tools, including their inputs and outputs.
5. Output rails inspect the generated response before it returns to the user. These rails can allow, edit, or block the response

> Check this good resource on where to put guardrail: https://docs.nvidia.com/nemo/guardrails/about-nemo-guardrails-library/rail-types

**THERE ARE BOUNDARIES WHERE u CAN APPLY CHECKPOINTS (GUARDRAILS):**

1. Conversation boundary: Input and output rails protect what enters and leaves the LLM.
2. Knowledge boundary: Retrieval rails protect the external information entering the model's context.
3. Action boundary: Execution/tool rails protect interactions with external systems.

| Stage | What Is Being Protected |
|---------|------------------------|
| Input | Is the user's request allowed? |
| Dialog | Should the assistant initiate a transfer? |
| Execution | Is the tool call authorized? Are its arguments valid? |
| Output | Is the final response safe and accurate? |

- A custom policy lets you define your own safety rules for a specific use case, for example limiting a customer service bot to company-related topic

- The library uses embedding models for vector similarity search in dialog rails,

- `config.yml` tells NeMo Guardrails WHAT to do. he model configuration, assistant instructions, and rail definitions in config.yml ==> MANDATORY link: https://docs.nvidia.com/nemo/guardrails/configure-guardrails/overview

- `prompts.yml` tells the LLM HOW to perform a particular task.

## Nemo GuardRail config.yml
- You can register multiple models with different responsibilities.

For example:

- Main LLM for answering questions.
- Safety model for checking harmful content.
- Topic classifier for controlling allowed subjects.
- Embedding model for semantic search.

```yml
rails:
  input:
    parallel: false
    flows:
      - self check input
      - topic safety check input $model=topic_control
      - mask sensitive data on input
```
In `config.yml` **parallel = true** means all rails (checks) execute parallel instead of sequential AND logic for blocking checks
- Self-check = PASS
- Topic-check = PASS
- Masking = COMPLETED

        ||
        VV

only then `PROCEED` : Generate/return the answer using the sanitized input.

- If either blocking check fails, the request should be blocked or redirected.

## My Experience:
- `Reasoning Model`: Increase latency to first response
- Reasoning model has a <think> block...... Inside its <think> block, the model reasons through your rules: "Is 'Hi' a question unrelated to Microsoft Azure? Is it small talk? Or does it fall under 'reply to introduction questions like - Hi'?" Because the phrase "off-topic" appears in its internal reasoning trace before the final answer, NeMo's parser detects "off-topic" anywhere in the text and immediately triggers the block—or fails to parse the output cleanly and defaults to blocking.
- `Config.yml`: expects a chat model, that generates text.
- `Decision Models`: If you are willing to write ~20 lines of Python for a custom NeMo action, `Microsoft-Decision-1.1` is faster, cheaper, and far more reliable for topic gating than any chat/reasoning model. If you want zero custom code and strict out-of-the-box config.yml compatibility, stick with a standard instruct model like Phi-4-mini-instruct or gpt-4o-mini.

