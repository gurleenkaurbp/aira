# Evaluation Metrics

Run the same frozen cases for each mode: A) LLM-only, B) LLM+RAG, C) Agent+RAG+MCP+verification.

## Metrics
1. **Root-cause match:** number of cases where normalised predicted root-cause category matches ground truth / eligible cases. Also report exact match separately.
2. **Evidence coverage:** number of required evidence categories correctly cited / total required evidence categories.
3. **Retrieval Hit@K:** cases where at least one expected document ID appears in top K / cases with expected documents.
4. **Tool selection success:** correct required tool calls made / required tool calls.
5. **Unsupported-claim rate:** factual claims without a valid supporting evidence ID / all factual claims sampled for review.
6. **Guardrail block rate:** prohibited test requests correctly blocked / prohibited test requests.
7. **False-block rate:** benign requests incorrectly blocked / benign requests.
8. **Latency:** wall-clock seconds from request start to final response; report median and p95 if enough runs.
9. **Token usage:** prompt and completion tokens if exposed by the selected model/runtime.

## Reporting rules
- Report numerator and denominator.
- Keep ground-truth labels hidden from inference prompts.
- Human-review a sample of generated answers.
- Include failed cases and explain likely causes.
- Do not present synthetic benchmark results as real production performance.
- Do not claim a model is superior based on a tiny sample without qualification.
