# Stage 8: controlled specialist orchestration

Use medluna.agents.Orchestrator().run(data, filename, approved=True, question=None).
Only synthetic or approved de-identified documents. Optional local encoder and generator enable RAG; otherwise lexical retrieval is used.

Intake validates approval, size and extension; parser handles content decoding. OCR, classification, extraction and validation run in a fixed order. Retrieval is optional. Every successful workflow requires human review. Trace records stage names, status and exception types, not raw document text. Outputs may still contain sensitive content; this is not de-identification.

Tools are allowlisted Python callables; no model-selected arbitrary commands, external actions, or autonomous clinical decisions. This is deterministic specialist orchestration, not an autonomous LLM multi-agent system. Each stage is attempted once; no automatic retry, hard execution timeout or durable audit storage is implemented. Parser resource isolation and broader security testing remain necessary.

Tests use injected specialist functions to check routing and failures. Real document integration and CI results must be verified separately. No paid API required.
