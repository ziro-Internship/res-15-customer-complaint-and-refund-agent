# Evals (Days 14–15)

## Objective

Evaluate the Customer Complaint & Refund Agent using 25 scripted test conversations, report the pass rate, trace agent execution with Langfuse, and fix failures identified during evaluation.

Test conversations: `evals/conversations.yaml`

Run evaluations using:

```powershell
.\.venv\Scripts\python.exe evals/run_evals.py
```

## Evaluation Results

| Run | Date | Pass rate | Main failures | Fix |
|---|---|---|---|---|
| v1 | 2026-12-29 | 96% (24/25) | `documentation-search`: complaint keyword caused complaint-search routing instead of document-search routing. | Identified the intent-routing overlap. |
| v2 | 2026-12-29 | 100% (25/25) | None | Moved document-search routing before complaint-search routing in `app/llm.py`. |

## Test Coverage

The 25 scripted conversations cover:

- Customer lookup
- Order lookup
- Order-item lookup
- Payment lookup
- Refund-status lookup
- Complaint search
- Calendar availability
- Policy and document search
- General record lookup
- Message approval
- Small talk and unsupported requests

## Pass-Rate Summary

- Total scripted conversations: 25
- Passed in final run: 25
- Failed in final run: 0
- Final pass rate: 100%

## Failure Analysis

Failed case in v1: `documentation-search`

Input: `find documents for complaint handling`

Expected tool: `search_documents`

Root cause: The offline intent router checked for the complaint keyword before checking document-search intent. As a result, the complaint-search tool was selected.

Resolution: The document-search routing block was moved before the complaint-search block in `app/llm.py`.

Verification: The final evaluation run passed all 25 scripted conversations, including `documentation-search`.

## Day 15 — Langfuse Tracing

Langfuse tracing was integrated into the agent using the Langfuse Python SDK and LangChain callback handler.

Implementation:

- Added `app/tracing.py` to initialize the Langfuse callback handler.
- Added optional tracing to graph invocations in `app/api.py`.
- Updated `evals/run_evals.py` to attach tracing callbacks to evaluation conversations.
- Added evaluation tags and metadata, including individual evaluation case IDs.
- Configured Langfuse credentials through environment variables in `.env`.
- Kept `.env` excluded from Git to protect credentials.

Verification:

- Langfuse SDK version: 5.4.0
- Authentication check: Successful
- Evaluation traces received by Langfuse: 25 root traces
- Evaluation tag: `day-15-eval`
- Individual evaluation case IDs were visible in trace metadata.
- Langfuse reported 198 child observations alongside the 25 root traces.
- Evaluation pass rate after tracing: 100% (25/25).

## Detailed Report

The evaluation runner generates the detailed case-by-case report at:

`evals/report.md`

## Conclusion

The agent achieved a final 100% pass rate across 25 scripted conversations after identifying and fixing the document-search intent-routing issue.

Langfuse successfully received all 25 evaluation root traces, confirming that tracing is connected and operational.

The complete project test suite passed all 51 tests.
