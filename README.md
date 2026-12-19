# Customer Complaint & Refund Agent

An AI-powered customer support agent designed to help restaurants and cafes handle delivery and dine-in complaints, verify order information, and recommend refunds or coupons according to business policies.

Built as part of the **Ziro.digital 20-Day Agent Internship**.

## Who Uses It

The primary users are customer support staff working in restaurants, cafes, and food delivery businesses.

They handle customer complaints about:
- Missing or incorrect food items.
- Cold or poor-quality food.
- Delayed deliveries.
- Order-related issues during dine-in.
- Refund and compensation requests.

## The Problem

Restaurant support teams often handle complaints manually through WhatsApp and other communication channels.

This can lead to:
- Slow responses to unhappy customers.
- Repeated manual order verification.
- Inconsistent refund or coupon decisions.
- Difficulty following company refund policies.
- Increased workload for customer support staff.

## What the Agent Does

The planned agent workflow will:

1. Understand customer complaints received through WhatsApp.
2. Identify the order and retrieve relevant order information.
3. Verify order facts using available records.
4. Check the applicable refund and compensation policies.
5. Recommend an appropriate refund or coupon.
6. Request human approval before taking sensitive actions, such as sending messages or processing compensation.

**Important:** The agent recommends actions based on verified information and configured policies. It must not invent order details or independently perform actions that require human approval.

## How It Works

The agent follows a tool-based workflow with human approval for sensitive actions.

```text
START
  |
  v
Receive Customer Complaint
  |
  v
Understand the Complaint
  |
  v
Look Up Order Information
  |
  v
Verify Order Details
  |
  v
Check Refund Policy
  |
  v
Recommend Refund or Coupon
  |
  v
Human Approval (if required)
  |
  v
Perform Approved Action
  |
  v
END
```

The agent workflow is designed around the following stages:

- **Input:** Customer complaint and order information.
- **Agent:** Understands the issue and decides which tool is needed.
- **Tools:** Retrieve order records and support approved actions.
- **Human approval:** Controls sensitive actions.
- **Output:** A policy-based recommendation or approved response.

## Technology Stack

- **Language:** Python
- **Agent framework:** LangGraph
- **LLM integration:** Configurable model provider
- **API:** FastAPI
- **Server:** Uvicorn
- **Data validation:** Pydantic
- **Environment configuration:** python-dotenv
- **Testing:** Pytest
- **Synthetic data:** Faker

## Project Setup

### 1. Clone the repository

```bash
git clone https://github.com/ziro-Internship/res-15-customer-complaint-and-refund-agent.git
cd res-15-customer-complaint-and-refund-agent
```

### 2. Create a virtual environment

**Windows:**

```bash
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

Configure the required model provider and API key if you want to use an external LLM. Refer to `.env.example` for the available settings.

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

Or start the API server:

```bash
uvicorn app.api:app --reload
```

The API will be available at:

`http://localhost:8000`

## Tests and Evaluations

Run the automated tests:

```bash
pytest -q
```

Run the agent evaluations:

```bash
python evals/run_evals.py
```

The evaluation report is generated at:

`evals/report.md`

## Deployment

The project includes Docker configuration.

To build and run the application:

```bash
docker compose up --build
```

Live Demo: To be added after deployment.

Demo Video: To be added.

## Repository Structure

| Path | Purpose |
|---|---|
| `app/` | Agent application and supporting modules |
| `config/` | Configuration files |
| `data/` | Sample data |
| `evals/` | Agent evaluation scripts |
| `scripts/` | Utility and data-generation scripts |
| `tests/` | Automated tests |
| `.env.example` | Example environment configuration |
| `PROBLEM.md` | Problem definition and user stories |
| `DATA_SCHEMA.md` | Data structure and field definitions |
| `DATA_CARD.md` | Dataset documentation |
| `DESIGN.md` | Agent architecture and workflow |
| `EVALS.md` | Evaluation approach |
| `ADOPTION.md` | Adoption and implementation guidance |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Docker build configuration |
| `docker-compose.yml` | Docker Compose configuration |

## Development Roadmap

The project is being developed through the Ziro.digital 20-Day Agent Internship.

| Day | Planned Work |
|---|---|
| 1 | Project kickoff and environment setup |
| 2 | Problem definition and user stories |
| 3 | Data schema |
| 4 | Synthetic data generation |
| 5 | Agent architecture and design |
| 6–7 | Tools and testing |
| 8 | Prompts and LLM integration |
| 9–11 | Agent graph and state management |
| 12 | API integration |
| 14–15 | Evaluations |
| 16 | Docker deployment |
| 17 | Adoption documentation |

## Safety and Responsible Usage

- Never commit API keys, passwords, or `.env` files.
- Use synthetic or authorized data for development and testing.
- Verify order information before recommending compensation.
- Follow configured refund and coupon policies.
- Require human approval for sensitive actions.
- Never send messages or process compensation without the required approval.
- Do not disclose another customer's private information.

## Project Goal

The goal is to build a reliable AI agent that reduces manual customer-support work, improves response consistency, and helps restaurant teams resolve complaints efficiently while keeping important decisions under human control.

---

**Project:** Customer Complaint & Refund Agent  
**Internship:** Ziro.digital 20-Day Agent Internship  
**Repository:** https://github.com/ziro-Internship/res-15-customer-complaint-and-refund-agent