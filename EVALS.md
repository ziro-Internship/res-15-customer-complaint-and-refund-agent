# Evals (Days 14-15)

## Objective

Evaluate the Customer Complaint & Refund Agent using 25 scripted test conversations and report the pass rate.

Test conversations: `evals/conversations.yaml`

Run evaluations using:

```powershell
.\.venv\Scripts\python.exe evals/run_evals.py
```

## Evaluation Results

| Run | Date | Pass rate | Main failures | Fix |
|---|---|---|---|---|
| v1 | 2026-12-29 | 96% (24/25) | `documentation-search`: complaint keyword caused complaint-search routing instead of document-search routing. | Traced the intent-routing overlap. |
| v2 (after tracing) | 2026-12-29 | 100% (25/25) | None | Moved document-search routing before complaint-search routing in `app/llm.py`. |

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

## Detailed Report

The evaluation runner generates the detailed case-by-case report at:

`evals/report.md`

## Conclusion

The agent achieved a final 100% pass rate across 25 scripted conversations after tracing and fixing the document-search intent-routing issue. The complete project test suite also passed all 51 tests.