
"""Tools available to the Customer Complaint & Refund Agent."""

from app.tools.example_tool import lookup_record, send_message
from app.tools.lookup import get_customer, get_order, get_order_items
from app.tools.search import search_complaints

TOOLS = [
    lookup_record,
    send_message,
    get_customer,
    get_order,
    get_order_items,
    search_complaints,
]

# Tools that need human approval before real-world actions.
NEEDS_APPROVAL = {"send_message"}
