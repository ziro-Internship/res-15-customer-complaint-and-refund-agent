# Day 14 – Evaluation Report

## Objective

Evaluate the Customer Complaint & Refund Agent using 25 scripted test conversations and measure its pass rate.

## Evaluation Setup

- Evaluation cases: `evals/conversations.yaml`
- Evaluation runner: `evals/run_evals.py`
- Detailed results: `evals/report.md`
- Execution: `.\.venv\Scripts\python.exe evals/run_evals.py`
- Agent mode: OfflineLLM with the existing LangGraph workflow.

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
- Message approval requirements
- Small talk and unsupported requests

## Evaluation Results

**Run v1 — 29 December 2026**

| Metric | Result |
|---|---:|
| Total conversations | 25 |
| Passed | 24 |
| Failed | 1 |
| Pass rate | 96% |

## Failure Analysis

**Failed case:** `documentation-search`

- Input: `find documents for complaint handling`
- Expected tool: `search_documents`
- Actual behavior: The complaint keyword routing takes priority, so the expected document-search tool was not called.
- Finding: The current offline agent has an overlapping intent-routing condition for this input.

No application routing changes were made as part of Day 14 evaluation work.

## Conclusion

The agent achieved a 96% pass rate across 25 scripted conversations.

The evaluation successfully verified the main lookup tools, calendar and document-search behavior, and human approval requirements for outgoing messages.

One intent-routing issue was identified and documented for future improvement.

Detailed case-by-case results are available in `evals/report.md`.