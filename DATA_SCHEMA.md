# Data Schema – Customer Complaint & Refund Agent

## 1. Overview

This document defines the data structure required for the Customer Complaint & Refund Agent.

The agent uses structured data to identify customers, retrieve order information, understand complaints, verify order items, and recommend refunds or coupons according to configured restaurant policies.

All sample records in this document are fictional synthetic data. No real customer information is used.

**Currency:** INR (Indian Rupees)

## 2. Database Tables

The initial data model contains five main tables:

1. Customers
2. Orders
3. Order Items
4. Complaints
5. Refund Requests

---

## 3. Table Definitions

### 3.1 Customers

Stores basic information about restaurant customers.

| Field | Data Type | Example | Description |
|---|---|---|---|
| customer_id | VARCHAR | CUST001 | Primary key |
| customer_name | VARCHAR | Rahul Sharma | Customer name |
| phone | VARCHAR | 9876501234 | Contact number |
| email | VARCHAR | rahul@example.com | Email address |
| city | VARCHAR | Hyderabad | Customer city |
| created_at | DATETIME | 2026-12-10 10:30:00 | Registration date |

**Sample Records**

| customer_id | customer_name | phone | city |
|---|---|---|---|
| CUST001 | Rahul Sharma | 9876501234 | Hyderabad |
| CUST002 | Priya Reddy | 9876501235 | Secunderabad |
| CUST003 | Arjun Kumar | 9876501236 | Hyderabad |

### 3.2 Orders

Stores customer order information.

| Field | Data Type | Example | Description |
|---|---|---|---|
| order_id | VARCHAR | ORD1001 | Primary key |
| customer_id | VARCHAR | CUST001 | References customers |
| order_type | VARCHAR | delivery | Delivery or dine-in |
| order_status | VARCHAR | delivered | Current order status |
| order_date | DATETIME | 2026-12-15 13:00:00 | Order date and time |
| total_amount | DECIMAL | 450.00 | Total order amount |
| payment_status | VARCHAR | paid | Payment status |
| payment_method | VARCHAR | UPI | Payment method |
| delivery_status | VARCHAR | delivered | Delivery status or N/A for dine-in |

**Sample Records**

| order_id | customer_id | order_type | order_status | total_amount | payment_status |
|---|---|---|---|---:|---|
| ORD1001 | CUST001 | delivery | delivered | 450.00 | paid |
| ORD1002 | CUST002 | delivery | delivered | 320.00 | paid |
| ORD1003 | CUST003 | dine-in | completed | 650.00 | paid |

### 3.3 Order Items

Stores individual food items belonging to each order.

| Field | Data Type | Example | Description |
|---|---|---|---|
| item_id | VARCHAR | ITEM001 | Primary key |
| order_id | VARCHAR | ORD1001 | References orders |
| item_name | VARCHAR | Chicken Biryani | Food item |
| quantity | INTEGER | 2 | Number of items |
| unit_price | DECIMAL | 200.00 | Price per item |
| item_status | VARCHAR | delivered | Item fulfillment status |

**Sample Records**

| item_id | order_id | item_name | quantity | unit_price | item_status |
|---|---|---|---:|---:|---|
| ITEM001 | ORD1001 | Chicken Biryani | 2 | 200.00 | delivered |
| ITEM002 | ORD1001 | Coke | 1 | 50.00 | delivered |
| ITEM003 | ORD1002 | Veg Biryani | 1 | 220.00 | delivered |
| ITEM004 | ORD1002 | Ice Cream | 1 | 100.00 | missing |

### 3.4 Complaints

Stores customer complaints and their resolution status.

| Field | Data Type | Example | Description |
|---|---|---|---|
| complaint_id | VARCHAR | COMP001 | Primary key |
| customer_id | VARCHAR | CUST001 | References customers |
| order_id | VARCHAR | ORD1001 | References orders |
| complaint_type | VARCHAR | cold_food | Complaint category |
| description | TEXT | Food arrived cold | Complaint details |
| complaint_channel | VARCHAR | WhatsApp | Source of complaint |
| complaint_date | DATETIME | 2026-12-15 14:00:00 | Complaint date |
| priority | VARCHAR | medium | Complaint priority |
| complaint_status | VARCHAR | open | Current complaint status |

**Sample Records**

| complaint_id | customer_id | order_id | complaint_type | complaint_channel | complaint_status |
|---|---|---|---|---|---|
| COMP001 | CUST001 | ORD1001 | cold_food | WhatsApp | open |
| COMP002 | CUST002 | ORD1002 | missing_item | WhatsApp | in_progress |
| COMP003 | CUST003 | ORD1003 | wrong_item | In-person | open |

### 3.5 Refund Requests

Stores refund and coupon recommendations and their approval status.

| Field | Data Type | Example | Description |
|---|---|---|---|
| refund_id | VARCHAR | REF001 | Primary key |
| complaint_id | VARCHAR | COMP001 | References complaints |
| refund_amount | DECIMAL | 200.00 | Requested or recommended amount |
| resolution_type | VARCHAR | partial_refund | Refund or coupon |
| reason | TEXT | Food quality issue | Reason for recommendation |
| approval_status | VARCHAR | pending | Approval status |
| approved_by | VARCHAR | MANAGER001 | Manager identifier, nullable |
| created_at | DATETIME | 2026-12-15 14:30:00 | Request date |

**Sample Records**

| refund_id | complaint_id | refund_amount | resolution_type | approval_status |
|---|---|---:|---|---|
| REF001 | COMP001 | 200.00 | partial_refund | pending |
| REF002 | COMP002 | 100.00 | coupon | approved |
| REF003 | COMP003 | 0.00 | escalation | pending |

**Note:** These are illustrative recommendations and statuses, not actual refund policy decisions. The configured policy and human approval determine the final action.

---

## 4. Relationships Between Tables

The tables are connected using primary keys and foreign keys.

| Relationship | Description |
|---|---|
| customers.customer_id → orders.customer_id | One customer can place multiple orders |
| orders.order_id → order_items.order_id | One order can contain multiple food items |
| customers.customer_id → complaints.customer_id | One customer can submit multiple complaints |
| orders.order_id → complaints.order_id | One order can have multiple complaints |
| complaints.complaint_id → refund_requests.complaint_id | A complaint can have multiple resolution requests |

### Relationship Diagram

```text
CUSTOMERS
   |
   | customer_id
   |
   +---------- ORDERS
   |              |
   |              | order_id
   |              |
   |              +-------- ORDER_ITEMS
   |
   +---------- COMPLAINTS
                  |
                  | complaint_id
                  |
                  +-------- REFUND_REQUESTS
```

## 5. Data Validation Rules

The agent must follow these validation rules:

1. Every customer must have a unique customer_id.
2. Every order must reference an existing customer.
3. Every order item must reference an existing order.
4. Every complaint must reference a valid customer and order.
5. Complaint and order customer IDs must match.
6. Refund amounts cannot be negative or exceed the verified order amount.
7. Refund recommendations must follow configured business policies.
8. Refunds and coupons requiring authorization must remain pending until human approval.
9. Missing or inconsistent order information must be flagged for review.
10. Customer contact information must be protected and not unnecessarily exposed.

## 6. How the Agent Uses the Data

Example scenario:

A customer reports through WhatsApp:

"My order ORD1002 is missing an ice cream. Please help me."

The agent follows this process:

1. Identify the customer and retrieve the order.
2. Verify that the order exists and belongs to the customer.
3. Retrieve the items associated with ORD1002.
4. Check whether the ice cream is marked as missing.
5. Identify the complaint category as `missing_item`.
6. Check the configured refund and coupon policy.
7. Recommend an eligible resolution.
8. Request manager approval when required.
9. Update the complaint and refund request status after the authorized action.

## 7. Synthetic Data Guidelines

- Use fictional customer names and contact details.
- Use unique customer, order, item, complaint, and refund IDs.
- Use INR for all monetary values.
- Maintain valid relationships between records.
- Include different complaint categories such as missing items, cold food, wrong items, and delayed delivery.
- Include both delivery and dine-in orders.
- Include positive, negative, and pending resolution scenarios.
- Never include real customer personal information.

## 8. Future Improvements

The schema can be extended with:

- Restaurant and branch information.
- Refund and coupon policy tables.
- Manager and support staff records.
- Complaint communication history.
- Refund transaction records.
- Audit logs for approval and resolution actions.

---

**Document:** DATA_SCHEMA.md  
**Project:** Customer Complaint & Refund Agent  
**Internship:** Ziro.digital 20-Day Agent Internship  
**Day:** 3 – Synthetic Data Design