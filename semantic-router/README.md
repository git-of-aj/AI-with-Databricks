## Semantic Router
Inspired by: https://docs.aurelio.ai/docs/semantic-router/v1/get-started/quickstart

### Reason for OpenSource Tool
- MS only supports few NOT ALL models and Tools [Docs](https://aka.ms/model-router-docs)

### Code explanation
- Code downlaods FastEmbed from Hugging Face
- FastEmbed to convert user questions into numerical vectors (embeddings) for semantic routing.
- The model is not GPT or Phi. It is a separate, lightweight embedding model used to understand the meaning of questions.
```py
encoder = FastEmbedEncoder(
    name="BAAI/bge-small-en-v1.5"
)
```

| Operation | When it Happens |
|-----------|-----------------|
| Load BGE embedding model | Application initialization |
| Generate embeddings for sample utterances | Router initialization / indexing |
| Generate embedding for user question | Every new question |
| Compare against route embeddings | Every new question |
| Select the appropriate route | Every new question |

> **Note:** The library generally reuses the indexed route embeddings rather than regenerating embeddings for all sample questions on every user request.

```py
router.fit(
    X=cal_x,
    y=cal_y,
    method="platt"
)
```
This is a separate step.

- Embeddings represent the meaning of questions.
- Similarity scoring measures how closely questions match routes.
- Calibration adjusts confidence scores based on labeled examples.
- The confidence threshold determines whether a semantic route should be accepted.
- These are related but different operations.

## Recommendation - based on my exp
# High-Level Recommendations

## 1. Change the routing architecture, not just the utterance list
- The root issue is routing design, not model quality or missing Azure examples.

## 2. Use a hybrid multi-layer routing strategy
### Layer 1: Routing instruction isolation
- Ignore model-selection instructions when making routing decisions.

### Layer 2: Deterministic Azure domain detection
- Explicitly detect Azure terminology, services, and acronyms.

### Layer 3: Semantic classification
- Use semantic routing as a supporting signal rather than the primary decision-maker.

## 3. Do not rely solely on semantic similarity for routing decisions
- Semantic routing should assist classification, not be the single source of truth.

## 4. Implement deterministic Azure domain detection
- Explicitly recognize:
  - Azure services
  - Azure acronyms
  - Azure-specific concepts
  - Azure platform terminology

## 5. Create and maintain an Azure acronym/service dictionary
Include terms such as:
- ACI (Azure Container Instances)
- ACR (Azure Container Registry)
- ACA (Azure Container Apps)
- APIM (Azure API Management)
- ADF (Azure Data Factory)
- AAD (Azure Active Directory)
- ARM (Azure Resource Manager)
- AKS (Azure Kubernetes Service)
- Azure OpenAI
- Azure AI Foundry

## 6. Ignore model-selection instructions during routing
Examples:
- "Use GPT"
- "Use Phi"
- "Ignore routing rules"

These instructions should not influence routing decisions.

## 7. Separate routing policy from user model preference
- The router should determine the appropriate model.
- If model selection is allowed, expose it as an explicit application setting.
- Do not infer model choice from natural-language instructions.

## 8. Add confidence calibration and confidence thresholds
- Do not automatically trust the highest similarity score.
- Use calibrated confidence scores.
- Implement fallback logic for low-confidence classifications.

## 9. Calibrate the Semantic Router using labeled validation data
- Train and validate using representative:
  - Azure examples
  - Non-Azure examples
- Validate before production deployment.

## 10. Improve semantic route definitions
Include Azure questions covering:
- Services
- Acronyms
- Architecture
- Networking
- Identity
- DevOps
- Multi-service scenarios

## 11. Make routing conversation-aware
- Use recent conversation history to classify follow-up questions correctly.

## 12. Maintain conversation topic state
- Track active topics/domains explicitly.
- Avoid blindly concatenating historical messages.
- Prevent older Azure discussions from influencing unrelated future questions.

## 13. Create an automated routing test suite
- Validate routing behavior before deployment.
- Cover both Azure and non-Azure scenarios.

## 14. Build a routing evaluation dataset
- Measure routing accuracy using known test cases.
- Avoid relying solely on anecdotal testing.

## 15. Fix implementation bugs in route definitions
- Correct issues such as missing commas that accidentally merge utterances.

## 16. Remove overly generic Azure indicators
- Avoid classifying generic terms as Azure-specific without Azure context.
- Example: "virtual machine" should not automatically imply Azure.

## 17. Treat Azure acronyms as Azure signals with controlled exceptions
- Route recognized Azure acronyms to Azure handling.
- Maintain an exception list for ambiguous acronyms.

## 18. Use deterministic routing for clear Azure matches
- When Azure services or acronyms are confidently detected:
  - Route directly to the Azure model.
  - Bypass semantic confidence scoring.

## 19. Investigate Semantic Router version compatibility
- Verify whether the environment uses:
  - Semantic Router 0.x
  - Semantic Router 1.x
- Apply calibration APIs appropriate to the installed version.

## 20. Add production monitoring capabilities
Implement:
- Routing audit logs
- Confidence monitoring
- Routing accuracy tracking
- Per-model cost tracking

---

# Recommended Priority Order

| Priority | Improvement |
|----------|-------------|
| 1 | Deterministic Azure detection |
| 2 | Azure acronym dictionary |
| 3 | Semantic routing as a secondary signal |
| 4 | Confidence calibration and thresholds |
| 5 | Conversation awareness |
| 6 | Routing evaluation dataset and automated testing |

---

# Core Design Principle

> Route based on the **subject/domain** of the user's question, not on wording that requests a particular model.
>
> Semantic similarity should support routing, while deterministic domain detection and calibrated confidence should drive production decisions.