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

### ====================   Research Paper Gyaan    =================================
# LLM Guardrails Review: Survey vs. Practical Architecture

I read both papers thoroughly. The second paper is more of a practical implementation proposal, while the first paper is a comprehensive academic survey of the entire LLM guardrail landscape.

---

# Executive Summary

## If you remember only 5 things from both papers

1. **Guardrails are not a silver bullet.** Current guardrails can be bypassed through jailbreaks, prompt injection, fine-tuning attacks, poisoned RAG data, and other techniques.  
   [[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

2. **Guardrails should be layered.** A single toxicity classifier or prompt filter is not enough. Effective systems combine privacy protection, toxicity detection, hallucination checks, prompt safety, policy enforcement, monitoring, and human review.  
   [[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf), [[2601.14298v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf)

3. **Safety must be applied throughout the lifecycle, not only at inference time.** Training data, fine-tuning data, prompts, retrieved documents, generated outputs, and agent actions all need controls.  
   [[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf), [[2601.14298v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf)

4. **Prompt injection and jailbreaks remain the biggest practical risk**, especially in RAG and agent-based systems. Attackers continuously find ways around filters.  
   [[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf), [[2601.14298v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf)

5. **Future guardrails will likely be hybrid systems**, combining ML models, symbolic rules, policy engines, governance processes, monitoring, and human oversight.  
   [[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

---

# Paper 1: 2406.02622v1.pdf

## "Safeguarding Large Language Models: A Survey"

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

This is the stronger and more valuable paper of the two.

## Main contribution

The paper creates a complete map of:

- Existing guardrail frameworks
- Safety challenges
- Jailbreak attacks
- Defense techniques
- Future guardrail architectures

It essentially asks:

> "How do we keep LLMs safe, and why are current solutions still insufficient?"

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

---

## A guardrail is an independent safety layer

The authors define guardrails as systems that sit between users and LLMs.

### Example flow

```text
User → Guardrail → LLM → Guardrail → User
```

Guardrails evaluate:

- Inputs
- Outputs
- Policies
- Risks
- Safety requirements

instead of relying solely on RLHF or model alignment.

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

### Key insight

Current industry is moving from:

> "Train the model to be safe"

toward

> "Add runtime safety controls around the model."

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

---

## Safety is much broader than toxicity

The paper identifies major safety dimensions:

| Property | Meaning |
|----------|----------|
| Hallucination | False information |
| Fairness | Avoid bias/discrimination |
| Privacy | Protect confidential information |
| Robustness | Resist attacks |
| Toxicity | Harmful speech |
| Legality | Illegal content |
| OOD Detection | Out-of-domain requests |
| Uncertainty | Know when model is unsure |

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

### Important takeaway

Many companies only focus on toxicity moderation.

The survey argues that a complete guardrail must cover all dimensions simultaneously.

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

---

## Major Guardrail Frameworks

### Llama Guard (Meta)

Input/output moderation model.

**Pros**

- Simple
- Fast
- Customizable

**Cons**

- Still just another LLM
- Can be bypassed

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

### NVIDIA NeMo Guardrails

Uses Colang rules and conversation flows.

**Pros**

- Policy driven
- Structured

**Cons**

- Depends on rule quality

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

### Guardrails AI

Output schema validation.

**Pros**

- Reliable structured outputs

**Cons**

- Mostly text-focused

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

### TruLens

Evaluation framework.

Measures:

- Groundedness
- Relevance
- Context quality

Strongly useful for RAG applications.

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

**Visual comparison of frameworks:**  
[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

---

## Hallucination is still unsolved

The paper's position:

Hallucinations originate from:

- Training data
- Alignment process
- Retrieval failures
- Inference behavior

No single technique fully solves it.

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

### Recommended mitigations

- Fact checking
- RAG
- External verification
- Confidence estimation
- Guardrails validating outputs

---

## Privacy is a major enterprise concern

The paper highlights:

LLMs can memorize training data.

### Risks

- PII leakage
- Proprietary data leakage
- Copyright leakage

### Suggested controls

- Differential Privacy
- PII filtering
- Watermarking
- Model unlearning
- Human review

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

This is highly relevant for enterprise RAG systems.

---

## Most important section: Jailbreak attacks

The paper gives perhaps one of the best summaries of jailbreak research.

It categorizes attacks into:

### White-box attacks

Attacker knows model internals.

Examples:

- GCG
- AutoDAN
- ColdAttack

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

### Black-box attacks

Most common in practice.

Examples:

- DAN
- DeepInception
- Prompt Injection
- PAIR
- GPTFuzzer

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

### Gray-box attacks

Especially dangerous for enterprise RAG.

Examples:

- Fine-tuning attacks
- PoisonedRAG
- Backdoor attacks

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

### Huge takeaway

The authors explicitly state:

> Current guardrails only marginally reduce jailbreak success rates.

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

---

## RAG introduces new attack surfaces

Attackers can poison:

- Vector databases
- Retrieved documents
- External knowledge sources

### Example

1. Inject malicious instructions into retrieved content
2. System unknowingly passes them to LLM
3. Prompt injection succeeds

This is extremely relevant to your recent work on RAG systems and Qdrant.

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

---

## Future direction: Neural + Symbolic guardrails

The strongest recommendation from the survey:

Future guardrails should combine:

- ML models
- Rule engines
- Logic
- Verification systems
- Human oversight

Instead of relying solely on another LLM.

[[2406.02622v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf)

---

# Paper 2: 2601.14298v1.pdf

## "Guardrails for trust, safety, and ethical development and deployment of LLMs"

[[2601.14298v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf)

This paper is much more implementation-oriented.

Its main value is the proposed architecture.

**Visual architecture:**  
[[2601.14298v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf)

---

## Core idea

The authors propose only three guardrail modules:

- PDS
- TDP
- PS

[[2601.14298v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf)

---

## PDS = Private Data Safety

### Purpose

Protect:

- PII
- PHI
- Proprietary data

### Examples

- Names
- Emails
- SSNs
- Business secrets
- Financial information

[[2601.14298v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf)

### Recommended tools

The paper specifically recommends:

- Microsoft Presidio
- BERT
- RoBERTa-based de-identification
- spaCy

[[2601.14298v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf)

### Interesting point

The authors emphasize protecting both:

- Personal data
- Enterprise intellectual property

which many privacy solutions ignore.

[[2601.14298v1.pdf | PDF]](https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf)

---

## TDP = Toxic Data Prevention

### ompare prompt embeddings against known attack prompts.

Uses SBERT.

https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf

#### DistilBERT classifier

Trained on HackAPrompt dataset.

- 601k+ prompt attack samples

https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf

#### Ensemble decision

If any layer detects danger:

> Block prompt.

https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf

**Visual overview:**  
https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf

---

## Most interesting contribution of Paper 2

### Adaptive Sequencing

Instead of fixed ordering, the authors allow:

```text
PDS → TDP → PS

or

PS → PDS → TDP

or

TDP → PS

or any combination
```

https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf

They call this:

> Flexible Adaptive Sequencing

**Visual workflow:**  
https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf

---

# Comparison of Both Papers

| Area | Paper 1 | Paper 2 |
|--------|----------|----------|
| Depth | Very deep | Moderate |
| Scope | Entire guardrail ecosystem | Specific architecture |
| Jailbreak analysis | Excellent | Limited |
| RAG security | Strong | Minimal |
| Prompt injection | Strong | Strong |
| Privacy | Strong | Very practical |
| Implementation guidance | Moderate | Strong |
| Enterprise use | Excellent | Excellent |

https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf, https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf

---

# What I Would Apply in a Real Enterprise RAG Project

Based on both papers, for a production RAG system (Azure AI Search/Qdrant/OpenAI/Azure OpenAI), I would implement:

## Input Guardrail

- Prompt injection detector
- PII detector
- Toxicity detector

## Retrieval Guardrail

- Document trust scoring
- Metadata validation
- Source allowlists

## Generation Guardrail

- Groundedness check
- Hallucination evaluation
- Citation enforcement

## Output Guardrail

- PII scan
- Toxicity scan
- Compliance checks

## Monitoring

- Red teaming
- Prompt logging
- Attack analytics

This layered architecture is exactly where both papers converge despite different approaches.

https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf, https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf

---

# Final Verdict

- **Paper 1 (2406.02622v1.pdf)** is the better research paper and provides a comprehensive understanding of modern LLM safety, guardrails, jailbreaks, and future directions.  
  https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf

- **Paper 2 (2601.14298v1.pdf)** is more of a practical blueprint showing how to build a guardrail pipeline using Privacy (PDS), Toxicity (TDP), and Prompt Safety (PS) modules.  
  https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf

- The biggest lesson from both papers is that **LLM safety is a system problem, not a model problem.** Safe deployment requires multiple layers of controls around the model, not just RLHF or content moderation.  
  https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2406.02622v1.pdf, https://ntlgnoida-my.sharepoint.com/personal/ananay_ojha_coforge_com/Documents/Microsoft%20Copilot%20Chat%20Files/2601.14298v1.pdf
