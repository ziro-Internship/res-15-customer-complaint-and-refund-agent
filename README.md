
# Customer Complaint & Refund Agent

An AI-powered customer support agent for restaurants and cafes. It helps support teams investigate customer complaints, retrieve verified order information, calculate policy-based refund recommendations, and create complaint tickets with human approval.

Built as part of the **Ziro.digital 20-Day Agent Internship**.

## Live Demo

**Web Chat:** https://res-15-customer-complaint-and-refund.onrender.com/

**Health Check:** https://res-15-customer-complaint-and-refund.onrender.com/health

The application provides a browser-based chat interface for interacting with the agent.

## Who Uses It

The primary users are customer support staff working in restaurants, cafes, and food delivery businesses.

The agent supports complaints involving:

- Missing or incorrect food items.
- Cold or poor-quality food.
- Delayed deliveries.
- Order-related issues.
- Refund and compensation requests.

## What the Agent Does

The agent can:

1. Understand customer complaints.
2. Retrieve customer and order information.
3. Check order items and payment information.
4. Search complaint records and project policy documents.
5. Calculate proposed compensation using configured refund rules.
6. Create complaint tickets.
7. Request human approval for sensitive actions.
8. Maintain conversation state using LangGraph checkpointing.

## Refund and Complaint Policy

The agent uses the configured restaurant refund policy.

| Complaint type | Proposed handling |
|---|---|
| Late delivery | If verified delivery time exceeds 50 minutes, propose a 100% refund of the verified order total. |
| Wrong item | Calculate a 100% refund using the verified price of the originally ordered item and affected quantity. |
| Missing item | Calculate a 100% refund using the verified price of the missing item and affected quantity. |
| Food safety or cold food | Escalate for human review. No automatic compensation. |

**Important safety limitation:** Refund calculations are recommendations. Refund tickets require manager approval. Recording an approval does not process a real payment or transfer money.

The agent must use verified records and must never invent customer, order, delivery, payment, or refund information.

## How It Works

The application uses a browser-based chat interface connected to a FastAPI backend and a LangGraph agent workflow.

1. A user submits a complaint through Web Chat.
2. FastAPI validates the request.
3. LangGraph invokes the agent with the conversation state.
4. The agent selects the appropriate tools.
5. The tools retrieve records, search documents, or calculate proposed compensation.
6. Sensitive actions enter a human approval workflow.
7. The agent prepares a structured response.
8. The response is returned to the browser.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the architecture diagram and component explanation.

## Technology Stack

- **Language:** Python
- **Agent framework:** LangGraph
- **LLM integration:** Configurable model provider
- **API:** FastAPI
- **Server:** Uvicorn
- **Data validation:** Pydantic
- **Configuration:** python-dotenv and YAML
- **Conversation checkpointing:** LangGraph MemorySaver
- **Tracing:** Langfuse
- **Testing:** Pytest
- **Synthetic data:** Faker
- **Deployment:** Docker and Render

## Available Agent Tools

The project registers the following tools:

| Tool | Purpose |
|---|---|
| `lookup_record` | Look up records |
| `get_customer` | Retrieve customer information |
| `get_order` | Retrieve order information |
| `get_order_items` | Retrieve order items |
| `search_complaints` | Search complaint records |
| `check_payment` | Check payment information |
| `get_refund_status` | Check refund request status |
| `check_calendar_availability` | Check configured calendar availability |
| `search_documents` | Search project policy and documentation |
| `calculate_refund` | Calculate proposed compensation |
| `create_complaint_ticket` | Create a complaint ticket |
| `send_message` | Demonstration message action requiring approval |

Some integrations are demonstration or local-data implementations. The project does not currently provide live payment processing, a production messaging integration, or a real external calendar integration.

## Client Configuration

Restaurant-specific settings are stored in:

`config/client.yaml`

The configuration includes:

- Client name and business type.
- City and language.
- Time zone and contact hours.
- Currency.
- Actions requiring human approval.

The client configuration loader is implemented in `app/client_config.py`.

See [ADOPTION.md](ADOPTION.md) for the client adoption guide and second-client configuration swap test.

## Project Setup

### 1. Clone the repository

```bash
git clone https://github.com/ziro-Internship/res-15-customer-complaint-and-refund-agent.git
cd res-15-customer-complaint-and-refund-agent
```

### 2. Create a virtual environment

**Windows:**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env`.

**Windows:**

```cmd
copy .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Configure an LLM provider if you want to use an external model. Langfuse tracing is optional and requires its own credentials.

Never commit `.env` or expose API keys.

### 5. Generate sample data

```bash
python scripts/generate_data.py --rows 200
```

### 6. Run the agent

Start the terminal-based agent:

```bash
python -m app.graph
```

Or start the browser-based application:

```bash
uvicorn app.api:app --reload
```

Open:

`http://localhost:8000`

Health endpoint:

`http://localhost:8000/health`

## Tests and Evaluations

Run the automated test suite:

```bash
pytest -q
```

Run the scripted agent evaluations:

```bash
python evals/run_evals.py
```

The evaluation report is generated at:

`evals/report.md`

The evaluation suite contains 25 scripted conversations.

## Deployment

The project includes Docker and Docker Compose configuration.

Build and start the application:

```bash
docker compose up --build
```

Stop the application:

```bash
docker compose down
```

The application is also deployed on Render:

https://res-15-customer-complaint-and-refund.onrender.com/

## Repository Structure

| Path | Purpose |
|---|---|
| `app/` | Agent application, graph, API, and supporting modules |
| `app/tools/` | Customer, order, complaint, payment, refund, and document tools |
| `app/prompts/` | System prompts and response schemas |
| `config/` | Restaurant client configuration |
| `data/` | Sample data and refund policy |
| `evals/` | Scripted evaluation cases and runner |
| `scripts/` | Utility and data-generation scripts |
| `tests/` | Automated tests |
| `ARCHITECTURE.md` | Architecture diagram and explanation |
| `ADOPTION.md` | Client adoption guide |
| `DESIGN.md` | Initial project design |
| `EVALS.md` | Evaluation documentation |
| `PROBLEM.md` | Problem definition and user stories |
| `DATA_SCHEMA.md` | Data structure and field definitions |
| `DATA_CARD.md` | Dataset documentation |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Docker image configuration |
| `docker-compose.yml` | Docker Compose configuration |
| `.env.example` | Example environment configuration |

## Safety and Responsible Usage

- Never commit API keys, passwords, or `.env` files.
- Use synthetic or authorized data for development and testing.
- Verify order and payment information before recommending compensation.
- Follow the configured refund policy.
- Require manager approval for refund tickets.
- Require approval before sensitive message actions.
- Never claim that a refund has been processed when only an approval decision has been recorded.
- Escalate food safety complaints for human review.
- Do not disclose another customer's private information.

## Project Goal

The goal is to reduce manual restaurant customer-support work, improve response consistency, and help support teams resolve complaints using verified information and configured policies while keeping sensitive decisions under human control.

---

**Project:** Customer Complaint & Refund Agent  
**Internship:** Ziro.digital 20-Day Agent Internship  
**Repository:** https://github.com/ziro-Internship/res-15-customer-complaint-and-refund-agent
