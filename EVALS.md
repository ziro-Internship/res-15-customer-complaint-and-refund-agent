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
| v1 | 2026-12-29 | 96% (24/25) | `documentation-search`: complaint keyword caused complaint-search routing instead of document-search routing. | Identified and documented the routing overlap. |
| v2 (after tracing) | Not run | Not available | Not run | No application code changes made during Day 14. |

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
- Passed: 24
- Failed: 1
- Pass rate: 96%

## Failure Analysis

Failed case: `documentation-search`

Input: `find documents for complaint handling`

Expected tool: `search_documents`

Observed behavior: The offline intent router checks for the complaint keyword before checking document-search intent. Therefore, the complaint-search tool is selected.

This issue was recorded as a known routing limitation. Application code was not modified as part of Day 14.

## Detailed Report

The evaluation runner generates the detailed case-by-case report at:

`evals/report.md`

## Conclusion

The agent achieved a 96% pass rate across 25 scripted conversations. The evaluation identified one intent-routing issue for future improvement.