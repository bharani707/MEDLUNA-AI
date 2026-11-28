# Stage 8: controlled specialist orchestration

Use medluna.agents.Orchestrator().run(data, filename, approved=True, question=None).
Only synthetic or approved de-identified documents. Optional local encoder and generator enable RAG; otherwise lexical retrieval is used.

Intake validates approval, size and extension; parser handles content decoding. OCR, classification, extraction and validation run in a fixed order. Retrieval is optional. Every successful workflow requires human review. Trace records stage names, status and exception types, not raw document text. Outputs may still contain sensitive content; this is not de-identification.

Tools are allowlisted Python callables; no model-selected arbitrary commands, external actions, or autonomous clinical decisions. This is deterministic specialist orchestration, not an autonomous LLM multi-agent system. Each stage is attempted once; no automatic retry, hard execution timeout or durable audit storage is implemented. Parser resource isolation and broader security testing remain necessary.

Tests use injected specialist functions to check routing and failures. Real document integration and CI results must be verified separately. No paid API required.

## Extended orchestration
OCR TimeoutError is retried once (maximum two attempts). Optional planner chooses only lexical or semantic retrieval; invalid outputs and planner exceptions retain the default. This is bounded model-assisted routing, not general autonomous planning. No hard timeout or process isolation is provided. Real synthetic PDF tests and three-case timing benchmark run in standard CI. Results pending verification.

## Verified benchmark
Run 46151784609: 60 tests passed in 1.70 seconds. Three synthetic digital PDFs completed with evidence_found and seven trace entries each: lab 0.0135 s, prescription 0.0043 s, discharge 0.0038 s; mean 0.0072 s. Lexical retrieval only; excludes model loading and scanned OCR. Not extraction accuracy or clinical validation. Pretrained planner smoke workflow added in 724457d; verification pending.

## Final pretrained workflow verification (2026-11-28)
Run 46151836261 succeeded with actual FLAN-T5 Small and MiniLM on a synthetic PDF. Raw planner output was `hemoglobin`, not an allowed route (`lexical` or `semantic`). The default semantic route was retained. Trace completed intake, OCR, classification, extraction, validation, planner, retrieval and review. Evidence: Hemoglobin: 12 g/dL, page 1, line 3, cosine similarity 0.7458708330153168. QA status evidence_only, answer null, generation_status incomplete_numeric_candidate, review required. This verifies safe fallback and actual model invocation, not successful model-directed tool selection. Stage 8 bounded orchestration milestone closed; reliable model-directed planning, hard execution timeouts, isolation and broader evaluation remain open. Earlier sections describing pending verification are historical. No clinical validation.
