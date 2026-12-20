
"""Read-only search tool for restaurant complaints."""

import json

from langchain_core.tools import tool

from app.tools.lookup import _load_records


@tool
def search_complaints(query: str) -> str:
    """Search complaints by complaint ID, customer ID, order ID, type, or description. Returns up to 10 matches."""

    query = query.strip().lower()

    if not query:
        return "[]"

    complaints = _load_records("complaints.json")

    searchable_fields = [
        "complaint_id",
        "customer_id",
        "order_id",
        "complaint_type",
        "description",
    ]

    matches = []

    for complaint in complaints:
        for field in searchable_fields:
            value = str(complaint.get(field, "")).lower()

            if query in value:
                matches.append(complaint)
                break

    return json.dumps(matches[:10], ensure_ascii=False)
