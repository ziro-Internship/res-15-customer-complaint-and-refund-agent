
# Customer Complaint & Refund Agent — Architecture

## 1. System Overview

The Customer Complaint & Refund Agent uses a browser-based chat interface, FastAPI backend, LangGraph orchestration, and a collection of tools to help restaurant support teams handle complaints.

## 2. Architecture Diagram

```mermaid
flowchart TD
    U["Customer Support User"]
    UI["Browser Web Chat"]
    API["FastAPI Application"]

    subgraph Backend["Agent Backend"]
        GRAPH["LangGraph Workflow"]
        AGENT["Agent Node"]
        APPROVAL["Human Approval Node"]
        TOOLS["Tool Execution Node"]
        FORMAT["Format Response Node"]
        MEMORY["MemorySaver Checkpointer"]
        CONFIG["Client Configuration"]
    end

    subgraph ToolLayer["Registered Agent Tools"]
        LOOKUP["Customer and Order Lookup"]
        COMPLAINT["Complaint Search and Ticket Creation"]
        PAYMENT["Payment and Refund Status"]
        CALC["Refund Calculation"]
        DOCS["Policy Document Search"]
        OTHER["Calendar and Message Actions"]
    end

    DATA["Restaurant Sample Data"]
    POLICY["Refund Policy Document"]
    TICKETS["Complaint Ticket Records"]
    LLM["Configured LLM / Offline Mode"]
    TRACE["Optional Langfuse Tracing"]

    U --> UI
    UI --> API
    API --> GRAPH

    CONFIG --> AGENT
    GRAPH --> AGENT
    AGENT <--> LLM
    AGENT --> APPROVAL
    APPROVAL -->|Approval required| U
    APPROVAL -->|Approved action| TOOLS
    APPROVAL -->|No pending action| FORMAT
    TOOLS --> AGENT
    AGENT -->|No tool call| FORMAT

    GRAPH <--> MEMORY
    AGENT -.-> TRACE
    API -.-> TRACE

    TOOLS --> LOOKUP
    TOOLS --> COMPLAINT
    TOOLS --> PAYMENT
    TOOLS --> CALC
    TOOLS --> DOCS
    TOOLS --> OTHER

    LOOKUP --> DATA
    COMPLAINT --> DATA
    COMPLAINT --> TICKETS
    PAYMENT --> DATA
    CALC --> DATA
    DOCS --> POLICY

    FORMAT --> API
    API --> UI
```

## 3. Main Components

### Browser Web Chat
- Provides the customer-support user interface.
- Sends messages to the backend.
- Displays agent responses and approval controls.

### FastAPI Backend
- `GET /` serves the browser chat interface.
- `GET /health` provides a health check.
- `POST /chat` validates and processes chat messages.
- `POST /approve` handles approval or rejection decisions.

### LangGraph Workflow

The graph contains four main nodes:

1. **Agent:** Interprets the conversation and selects tools.
2. **Approval:** Checks whether a requested action needs human approval.
3. **Tools:** Executes registered tools when permitted.
4. **Format Response:** Creates the structured agent response.

The graph can return to the agent after tool execution to continue the conversation.

### Conversation Memory
LangGraph `MemorySaver` maintains checkpointed conversation state using the conversation thread ID.

### Client Configuration
`config/client.yaml` contains restaurant-specific settings such as client name, business type, city, language, time zone, contact hours, currency, and approval requirements.

### Tool Layer
The registered tools support:
- Customer and order lookup.
- Complaint searching and ticket creation.
- Payment and refund-status checks.
- Policy-based refund calculations.
- Policy document search.
- Calendar availability checks.
- Demonstration message actions.

### Optional Observability
Langfuse tracing records agent execution when valid tracing credentials are configured.

## 4. Human Approval and Refund Safety

- Sensitive message actions require approval.
- Refund tickets are created with a pending manager approval status.
- A manager can approve or reject a refund ticket.
- The approval decision is recorded in the ticket workflow.
- Approval does not initiate a real payment or process a refund.
- Food safety complaints require human review.

## 5. Deployment

The application can run locally using Uvicorn or Docker Compose and is deployed as a web application on Render.

**Live Demo:** https://res-15-customer-complaint-and-refund.onrender.com/

**Health Check:** https://res-15-customer-complaint-and-refund.onrender.com/health
