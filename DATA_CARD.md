# DATA CARD – Customer Complaint & Refund Agent

**Project:** Customer Complaint & Refund Agent  
**Internship:** Ziro.digital 20-Day Agent Internship  
**Day:** 4 – Synthetic Data Generation

## 1. Dataset Overview

This dataset contains fictional customer, restaurant order, food item, complaint, and refund request records. It is designed to test the Customer Complaint & Refund Agent in restaurant and cafe scenarios.

The dataset represents common customer complaints, including missing items, cold food, wrong items, and delayed delivery.

All monetary values are represented in Indian Rupees (INR).

## 2. Data Generation Method

The dataset was generated using Python and the Faker library.

- **Library:** Python Faker 40.83.0
- **Locale:** en_IN
- **Random seed:** 42
- **Generation script:** `scripts/generate_data.py`
- **Command:** `python scripts/generate_data.py --rows 50 --seed 42`

ChatGPT was used to help draft realistic fictional customer complaint message templates. Python randomly selects these messages when generating complaint records.

No live LLM API call is currently integrated into the generation script.

## 3. Dataset Files and Record Counts

| File | Description | Records |
|---|---|---:|
| customers.json | Fictional customer information | 50 |
| orders.json | Restaurant orders | 100 |
| order_items.json | Food items belonging to orders | 238 |
| complaints.json | Customer complaint records | 44 |
| refund_requests.json | Refund and resolution requests | 37 |

**Total generated records: 469**

The original `sample.json` file is retained separately and is not included in these counts.

## 4. Data Characteristics

The dataset includes:

- Indian-style fictional customer names.
- Hyderabad and other Indian city locations.
- Restaurant food items such as biryani, dosa, naan, fried rice, and ice cream.
- Order amounts in Indian Rupees.
- Delivery and dine-in orders.
- WhatsApp, phone, and in-person complaint channels.
- Missing item, cold food, wrong item, and delayed delivery complaints.
- Refund, coupon, and escalation request examples.

## 5. Privacy and Safety

- No real customer records were used.
- Customer email addresses use the reserved `example.com` domain.
- Phone values are deliberately fictional, non-routable placeholders.
- All customer names, order IDs, and transactions are synthetic.
- No real payment credentials or personal customer information are included.
- Refund requests are generated with pending approval status.
- No actual refunds or payments are processed by this dataset.

## 6. Validation Performed

The Python generator validates:

1. Unique customer, order, item, complaint, and refund IDs.
2. Orders reference existing customers.
3. Order items reference existing orders.
4. Complaints reference valid customers and orders.
5. Complaint customer IDs match their order customer IDs.
6. Refund amounts are non-negative and do not exceed the associated order total.
7. Generated refund requests remain pending approval.

The generator completed successfully with the message:

`Validation successful. All generated records are synthetic.`

## 7. Known Limitations

- The dataset is synthetic and does not represent actual restaurant customer behaviour.
- Complaint messages use predefined ChatGPT-assisted templates rather than live LLM generation.
- Restaurant names, branch information, and real delivery tracking are not included.
- Refund amounts are illustrative and are not calculated using a real restaurant refund policy.
- The dataset does not include real payment transactions.
- Additional testing with more diverse complaint scenarios is required.

## 8. Intended Use

This dataset can be used for:

- Testing customer and order lookup.
- Testing complaint classification.
- Verifying relationships between orders and complaints.
- Testing refund request validation.
- Demonstrating human approval workflows.
- Evaluating the Customer Complaint & Refund Agent with fictional examples.

**Conclusion:** This dataset provides a safe synthetic foundation for developing and testing the Customer Complaint & Refund Agent without exposing real customer information.
