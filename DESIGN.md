# Agent Design (Day 5)

## 1. Graph

The Customer Complaint & Refund Agent uses LangGraph to manage customer complaints through multiple steps.

```mermaid
flowchart TD
    A([START]) --> B[Receive Customer Message]
    B --> C[Agent: Understand Complaint]
    C --> D{Need a Tool?}

    D -->|No| K[Prepare Customer Response]
    D -->|Yes| E[Select Required Tool]

    E --> F{Sensitive Action?}
    F -->|No| G[Execute Tool]
    F -->|Yes| H[Human Approval]

    H --> I{Approved?}
    I -->|Yes| G
    I -->|No| J[Reject Action and Explain]

    G --> L[Return Tool Result to Agent]
    L --> C

    J --> C
    K --> M[Update Complaint Status]
    M --> N([END])
```

### Workflow explanation

1. Customer submits a complaint.
2. The LLM understands and classifies the complaint.
3. The agent decides whether a tool is needed.
4. It retrieves customer and order details.
5. It checks refund eligibility and calculates the amount.
6. Sensitive actions wait for human approval.
7. Approved actions are executed.
8. The agent prepares a response and updates the complaint status.

## 2. State

State stores the information that the agent needs while processing a complaint.

| Key | What it holds |
|---|---|
| messages | Customer and agent conversation history |
| customer_id | Customer identification |
| order_id | Related order identification |
| complaint_type | Missing item, cold food, wrong item or delayed delivery |
| order_details | Retrieved order information |
| pending_action | Sensitive action waiting for approval |
| approved | Human approval status |
| tool_result | Result returned by a tool |
| refund_amount | Calculated refund amount |
| final_response | Final customer response |
| complaint_status | Current complaint status |

## 3. Tools

Tools allow the agent to interact with the restaurant's data and perform required operations.

| Tool | What it does | Needs approval? |
|---|---|---|
| lookup_customer | Search customer records | No |
| lookup_order | Search order records | No |
| get_order_items | Retrieve items in an order | No |
| check_refund_policy | Check refund eligibility | No |
| calculate_refund | Calculate eligible refund | No |
| create_refund_request | Create a pending refund request | No |
| issue_refund | Execute an approved refund | Yes |
| send_message | Send a customer-facing message | Yes |

The initial tools will use our synthetic JSON datasets. Later, they can be connected to a database and external services.

## 4. Routing

The agent uses conditional routing to decide the next step.

- If the complaint is incomplete, ask the customer for more information.
- If the order is not found, request correct order details.
- If the order is verified, check the complaint against the ordered items.
- If a refund is eligible, calculate the amount.
- If a sensitive action is required, request human approval.
- If approved, execute the permitted action.
- If rejected, prepare an alternative response.
- If processing is successful, update the complaint status.

## 5. Human Approval Points

Human approval is required for sensitive actions to prevent incorrect refunds and unauthorized communication.

### Refund approval
- The agent verifies the order.
- The agent checks the refund policy.
- The agent calculates the refund amount.
- The manager reviews and approves or rejects the refund.
- The refund is executed only after approval.

### Customer communication
Messages involving special compensation, disputed cases or sensitive information should be reviewed before sending.

### Unusual complaints
Cases involving mismatched orders, duplicate refund requests or suspicious information are escalated to support staff.

## 6. What the Agent Must Never Do

1. Never make up order details, prices or refund amounts.
2. Never approve or execute restricted refunds without required human approval.
3. Never send sensitive messages without required approval.
4. Never expose another customer's personal information.
5. Never process a refund without verifying the related order.
6. Never claim a refund is completed if the operation failed.
7. Never ignore the restaurant's refund policy.

## 7. Technology

- Python – Core application and tool development.
- LangGraph – Agent workflow and conditional routing.
- LLM – Complaint understanding and response generation.
- Python Faker – Synthetic data generation.
- JSON – Initial data storage.
- Human-in-the-loop – Sensitive action approval.

## 8. Conclusion

The design provides a structured workflow for the Customer Complaint & Refund Agent. The LLM understands complaints, tools retrieve and process information, LangGraph manages the workflow, and human approval protects sensitive actions.

This architecture will serve as the foundation for implementing the actual agent in the upcoming development tasks.
