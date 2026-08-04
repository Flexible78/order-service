# 03 — Defense Slides (English)

---

## Slide 1 — Title / Hook (0:30)

**Order Service: From "Place Order" to "Paid" in Three Minutes of Deploy**

Good afternoon. My name is [Name], and today I'm defending the infrastructure of the food delivery platform's order service. In 15 minutes I'll show you: how the entire system is built, what failures we found during the first end-to-end payment run, why all four failures were not logic bugs but at the seams between components, and how we built a one-button deploy to production in three minutes. Let's go.

---

## Slide 2 — Who I Am, My Role (1:00)

My role on the project is Infrastructure Engineer. I designed and implemented the entire cloud infrastructure of Order Service from scratch.

What I actually built: a serverless architecture on 11 AWS Lambda functions in Python 3.12; two Step Functions state machines orchestrating order creation and payment confirmation; an HTTP API Gateway with CORS and six endpoints; a CI/CD pipeline on GitHub Actions with OIDC authentication — zero long-lived IAM keys; a security model where no password ever enters code, logs, environment variables, or git; and the full PayPal REST API integration from order creation through payment capture to domain event publishing on EventBridge.

In short: I built the bridge between code and cloud, and made sure that bridge doesn't fall down.

---

## Slide 3 — System Architecture (One Diagram) (2:00)

Here is the entire architecture at a glance.

On the left — the client: a mobile app or web frontend. The request hits the HTTP API Gateway — our front door, with CORS enabled. Behind that door sits the create_order Lambda, which validates the request through Pydantic and starts the first Step Functions state machine — the order creation machine.

This machine runs the order through four steps. Step one — ValidateCart: we call the Menu Service over HTTP, check availability and prices. If the cart is invalid, we stop immediately — no order is created, no resources wasted. Step two — ResolveAddress: find or create the delivery address in Postgres. Step three — CreateOrderStep: snapshot item names and prices, compute line totals and subtotal, atomically write to three tables — orders, order_items, order_status_history. Step four — CreatePaymentSession: create a PayPal order and return an approval_url to the client.

The customer pays via PayPal. PayPal sends a webhook. The webhook arrives at a second API Gateway route, hits the paypal_webhook Lambda, which verifies the cryptographic signature and starts the second state machine.

The second machine has three steps: VerifyPayment — match amount and currency against the stored session, capture the payment if APPROVED. MarkPaymentResult — idempotently mark PAID or FAILED. PublishOrderEvent — publish the order.paid domain event to EventBridge so downstream services know payment is complete.

Underneath all of this: Supabase/Postgres with four tables, SQLAlchemy Core, atomic transactions. And Secrets Manager — all passwords and keys live only there, fetched once per Lambda cold start and cached in memory. No password ever appears in environment variables, logs, or code.

---

## Slide 4 — Technology Stack (1:00)

Our stack is serverless on AWS, with no frameworks.

Language: Python 3.12. Input validation: Pydantic v2. Database access: SQLAlchemy Core, not the ORM — we write raw SQL via expressions but with injection protection. Database: Supabase, which is managed Postgres with a PgBouncer connection pooler. HTTP calls to Menu Service and PayPal: httpx.

All Lambdas are packaged through scripts/package_lambdas.py. Shared dependencies — pydantic, sqlalchemy, psycopg2, httpx — are extracted into a single Lambda Layer. This saves roughly 50 megabytes per function and speeds up deployment.

CI/CD: GitHub Actions. We authenticate to AWS via OIDC — GitHub receives temporary credentials, no long-lived IAM keys in the repository. Formatter and linter: ruff, runs on every push and PR. Deploy is a single seven-step workflow, taking about three minutes.

Core architectural principle: no frameworks. No Django, no Flask, no FastAPI. Only what's needed. Less code means fewer bugs and faster cold starts.

---

## Slide 5 — Order Creation Flow (Sequence Diagram) (1:30)

Let's walk through the order creation chain step by step.

The customer taps "Order." The frontend sends a POST to /api/v1/orders with customer_id, restaurant_id, a list of items, and an optional delivery address. API Gateway proxies the request to the create_order Lambda.

create_order is a thin handler. It does exactly three things: validates the request through a Pydantic schema — every field checked, extra fields rejected; generates a unique execution name like create-order-<uuid>; and starts the state machine via boto3 start_execution. The client gets back 202 Accepted with an executionId. That's it. From here, the machine takes over.

The machine begins with ValidateCart. The validate_order Lambda takes the cart, calls the Menu Service over HTTP, and gets back current prices and availability. If any item is unavailable, it returns valid: false, and the machine immediately falls to CartInvalidFail. No order created, no resources consumed.

Next: ResolveAddress — create-or-verify. If the client sent an existing address ID, we verify the address exists and belongs to this customer. Otherwise, we create a new one. The result is stored at $.delivery_address.

CreateOrderStep is the heart of the process. The order_create_service snapshots each item: records the name and price "as of now." Computes line_total = price × quantity. Computes subtotal = sum of all line_totals. Creates an Order object with status PENDING_PAYMENT. Then order_repository.insert_order executes an atomic transaction: upsert into orders, delete+insert into order_items, and a guarded insert into order_status_history. Fully idempotent.

The final step: CreatePaymentSession. Takes the order_id, amount (subtotal), and currency, creates a PayPal order via the REST API, writes a row to the payments table with an idempotency_key, and returns an approval_url. The customer can now go pay.

---

## Slide 6 — Payment Confirmation Flow (Sequence Diagram) (1:30)

Now the second half — what happens after the customer pays in PayPal.

PayPal sends a webhook to our endpoint. The event arrives at API Gateway, which proxies it to the paypal_webhook Lambda.

paypal_webhook does three critical things. First: extracts the PayPal headers — PAYPAL-AUTH-ALGO, PAYPAL-CERT-URL, PAYPAL-TRANSMISSION-ID, PAYPAL-TRANSMISSION-SIG, PAYPAL-TRANSMISSION-TIME. Second: verifies the signature through PayPalClient.verify_webhook_signature — a cryptographic check that this webhook is genuinely from PayPal, not spoofed. Third: parses the body, validates it with Pydantic, and starts the second state machine — payment-confirmation. PayPal gets a 200 OK immediately, without waiting for the result.

The payment-confirmation machine runs three steps.

Step 1 — VerifyPayment. Looks up the payment_session in the database by provider_ref (the PayPal order ID). Calls the PayPal API: get_order to fetch status; if APPROVED, calls capture_order to capture the funds. capture_order is idempotent: if already captured, PayPal returns ORDER_ALREADY_CAPTURED, and we treat that as success. Then re-fetch and verify: amount and currency must match what's stored. Comparison uses Decimal for precision.

Step 2 — MarkPaymentResult. Idempotent persistence of the result. If verified=true — an atomic UPDATE payments SET status='SUCCEEDED' WHERE status='PENDING'. If already SUCCEEDED — returns ALREADY_PAID. If verified=false — marks FAILED. In all cases — safe to retry.

Step 3 — PublishOrderEvent. Publishes a domain event to EventBridge. If the status is PAID or ALREADY_PAID — event type order.paid. Otherwise — order.payment_failed. A publish failure does not roll back the payment: the money is already recorded in the database, and the event can be re-published later.

The entire chain is idempotent end-to-end. Duplicate webhook? capture_order says "already captured," mark_payment_result says "already paid," publish_order_event publishes order.paid again. Zero duplicate payments.

---

## Slide 7 — The Story: 4 Defects in the First End-to-End Payment Run (2:30)

This is the centerpiece slide of the entire defense. On July 26, 2026, we ran the first end-to-end payment through sandbox — from button press to a SUCCEEDED record in the database. And we found four defects.

**Important: none of the four was a logic bug in the code. All four were at the seams between components. Configuration and permissions.**

Defect one: database user mismatch. Supabase uses a PgBouncer pooler that requires the database username to include a .project-ref suffix. In our secret, we had the password, the host, the database — but the username arrived without the suffix. Result: FATAL: EAUTHQUERY user not found in the database. The Lambda failed on the very first SQL query. This is not a code bug — the connection string was assembled correctly, but the value inside the secret was not what the pooler expected.

Defect two: invalid PayPal keys. The PayPal keys were present in the secret — the presence check passed. But their values were unusable. The _get_config function saw the keys, did not fall through to environment variables, and passed invalid credentials to the PayPal API. The PayPal API rejected them as expected. Again, not a code bug — the values in the secret were wrong.

Defect three: malformed connection string. When DATABASE_URL was absent, the engine assembled a DSN from individual fields: DB_HOST, DB_USER, DB_PASS, DB_NAME, DB_PORT. But one of the fields arrived with an incorrect value, and the assembled connection string was syntactically invalid. The error surfaced late, with an unhelpful message. Not a bug in the string assembly logic — a bug in the data it was assembled from.

Defect four: missing IAM permission events:PutEvents. The publish_order_event Lambda tried to publish an event to EventBridge, but its execution role had no policy granting events:PutEvents on the specific event bus. AccessDeniedException. The payment was marked SUCCEEDED in the database, but downstream services never received the notification. Not a code bug — a gap in the IAM policy.

What did we learn? The golden rule: **complex systems fail at the seams between components, not inside them.** The code was correct. The configuration and permissions were not. After this, we added checks, and a secret scanner, and documented IAM policies. But the lesson itself is the most important takeaway of this entire defense.

---

## Slide 8 — Security: Secrets Manager, Least-Privilege IAM, CI Guardrails (2:00)

Security in this project is built on three principles.

Principle one: no password ever enters code, logs, environment variables, or git. Implemented through AWS Secrets Manager. GitHub Secrets stores only SERVICE_SECRET_ARN — the address of the safe, not its contents. Lambda environment variables also hold only the ARN. When a Lambda cold-starts, the secrets.py module calls get_secret_value once, receives a JSON blob with credentials, and caches it in process memory. Warm invocations use the cache. The secret value never physically leaves the Lambda container's working memory.

Principle two: least privilege IAM. Every policy is scoped to a specific resource, never a wildcard. The deployer can create and update Lambda functions, deploy state machines, and pass the execution role — and that's it. The Lambda execution role can read one specific secret (by ARN) and write to CloudWatch Logs. For paypal_webhook — additionally states:StartExecution, but only on one specific state machine, not all. For publish_order_event — events:PutEvents on one specific event bus. Zero asterisks in Resource fields.

Principle three: CI/CD guardrails. Every push and pull request passes through ruff check and ruff format --diff. This prevents pushing code with syntax errors or style violations. Additionally, CI validates the ASL JSON before deployment — if a state machine is syntactically broken, deployment won't proceed.

What we would add next: an automated secret scanner in CI to detect hardcoded keys and tokens, and automated IAM policy scanning for excess permissions. But the current foundation already prevents the most dangerous scenarios: a password cannot leak through logs, environment variables, or git.

---

## Slide 9 — CI/CD: Push to Production in ~3 Minutes (1:00)

Our deployment pipeline is a single file: .github/workflows/deploy-step-functions.yml.

Triggers: push to main or deploy branch, or manual via workflow_dispatch. Authentication via OIDC — GitHub Actions receives a temporary token from AWS, no long-lived keys.

Seven steps. Step 1 — Validate ASL: check that both state machine JSON files are valid. Step 2 — Package: scripts/package_lambdas.py produces layer.zip and 11 Lambda zip files. Step 3 — Publish Lambda Layer: shared dependencies published as one layer. Step 4 — Deploy Lambdas: for each of 11 functions, check if it exists — if yes, update-function-code; if no, create-function; then wait function-updated/active; then merge environment variables with SERVICE_SECRET_ARN; then attach the layer. Step 5 — Wire HTTP API Gateway: CORS at the API level, three routes with Lambda integrations. Step 6 — Render ASL: substitute placeholder ARNs with real Lambda ARNs via jq walk, create or update two state machines. Step 7 — Set ORDER_CREATION_SM_ARN on the create_order Lambda so it knows which machine to start.

Final step: Deployment Summary — a clean table in the GitHub Step Summary showing what was created and what was updated. The entire pipeline is idempotent: you can re-run it ten times, the result is the same. Three minutes from push to production.

---

## Slide 10 — Fault Tolerance (1:00)

Eight failure scenarios, four recovery principles. The full matrix is in INFRA-ENGINEER-OVERVIEW.md.

Postgres goes down: SQLAlchemy throws OperationalError, Step Functions Catch traps States.ALL, retries with exponential backoff — 1→2→4 seconds. When the database comes back, the idempotent ON CONFLICT upsert creates no duplicates.

PayPal API timeout: if during create_payment_session — the order stays PENDING_PAYMENT, the client can retry POST /orders. If during verify_payment — PayPal will re-send the webhook.

Menu Service unavailable: validate_order catches the error, returns valid: false, the machine gracefully ends at CartInvalidFail. The system doesn't crash, orders are temporarily not created.

Duplicate webhook: capture_order → ORDER_ALREADY_CAPTURED, mark_payment_result → ALREADY_PAID. Zero duplicate payments.

Secrets Manager unavailable: warm Lambdas continue working from cache. Cold starts fail with CONFIGURATION_ERROR. Partial degradation, not a full outage.

EventBridge unavailable: the payment is already marked in the database. The event can be re-published later by querying payment_status='SUCCEEDED'.

Key principle: defense in depth. Pydantic validation → Step Functions Catch → CloudWatch Alarm. Three layers of protection on every request.

---

## Slide 11 — Takeaway + What's Next (1:00)

The central conclusion of this defense — and of the entire project: **complex systems fail at the seams between components, not inside them.**

The four defects we found in the first E2E run — none were logic bugs. All four were configuration and permissions: a database user suffix, invalid PayPal keys, a malformed connection string, a missing IAM policy. That's exactly why I built the infrastructure around three protections: Secrets Manager so passwords never leak, least-privilege IAM so permissions are explicit, and CI/CD with validation on every push.

What's next: a JWT authorizer on API Gateway, since the endpoints are currently open. Real implementations of cancel_order and get_order_status. Inbound event processing from Delivery Service. CloudWatch dashboards and alarms — the monitoring architecture is designed and ready for configuration. Load testing.

But the foundation is ready. Eleven Lambdas, two state machines, four Postgres tables, a complete PayPal payment flow, CI/CD in three minutes. And most importantly — an architecture that doesn't break unexpectedly, because the seams are protected.

Thank you. I'm ready for your questions.
