
# Client Adoption Kit

## Overview

The Customer Complaint & Refund Agent can be configured for different restaurant and cafe clients without changing the core graph implementation.

Client-specific settings are maintained in `config/client.yaml` and loaded by `app/client_config.py`.

## 1. Configure a new client

Copy the existing `config/client.yaml` and update these fields:

| Setting | Description |
|---|---|
| client_name | Business name |
| business_type | Restaurant or cafe |
| city | Business location |
| language | Preferred response language |
| timezone | Business timezone |
| contact_hours | Customer support hours |
| currency | Business currency code |
| needs_approval | Actions requiring human approval |

Example:

```yaml
client_name: Spice Garden Restaurant
business_type: restaurant
city: Hyderabad
language: en
timezone: Asia/Kolkata
contact_hours: "09:00-21:00"
currency: INR
needs_approval:
  - send_message
```

## 2. Prepare the client's data

Prepare customer, order, order-item, complaint and refund data using the formats documented in `DATA_SCHEMA.md`.

Use verified business records. Never substitute fabricated customer, payment or refund information for real records.

## 3. Configure environment variables

Create a local `.env` file using `.env.example` as a reference.

Configure the required model credentials and optional tracing credentials.

Never commit `.env` or expose API keys.

## 4. Install and run

Install dependencies:

```powershell
pip install -r requirements.txt
```

Start the application:

```powershell
docker compose up --build
```

Open the web chat at:

`http://localhost:8000/`

## 5. Connect a customer channel

The existing web chat is available as the customer interaction channel.

Additional channels such as WhatsApp or Telegram require separate integrations.

## 6. Human approval and safety

- Sending customer messages requires human approval.
- Refund proposals follow the documented refund policy.
- Refunds requiring manager approval remain pending until a manager decision.
- Food-safety complaints require human review.
- The system must not claim that a refund has been processed when it has only been proposed.

## 7. Second-client swap test

The same `build_graph()` implementation was tested with two different client configurations.

| Setting | First client | Second client |
|---|---|---|
| Client | Spice Garden Restaurant | Blue Orchid Cafe |
| Business type | restaurant | cafe |
| City | Hyderabad | Bengaluru |
| Language | en | en |
| Timezone | Asia/Kolkata | Asia/Kolkata |
| Contact hours | 09:00-21:00 | 08:00-22:00 |
| Currency | INR | INR |

The automated test `tests/test_client_adoption.py` verifies that:

1. Each graph receives the correct client name and city in its system context.
2. One client's configuration does not appear in the other client's system context.
3. `send_message` still requires human approval, even if it is omitted from the client approval list.

### Swap test results

- Client configuration swap test: PASS
- Mandatory approval safeguard test: PASS
- Complete project test suite: 53 passed

Run the tests with:

```powershell
python -m pytest -q
```

## 8. Deployment and integration considerations

Changing `config/client.yaml` changes the agent's client-facing configuration. Restart or rebuild the application after changing the configuration.

The current project uses its existing demonstration data and restaurant-oriented tools. Separate production customer databases, tenant isolation, live payment integrations and external messaging integrations must be configured and verified before onboarding independent businesses.

The adoption kit demonstrates configuration-based client switching; it does not claim that production multi-tenant data isolation is already implemented.
