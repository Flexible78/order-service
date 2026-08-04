# Defense Presentation Outline — Order Service Infrastructure

> **Total time:** 15:00 (900 seconds)  
> **Presenter role:** Infrastructure / DevOps / Cloud Engineer  
> **Languages:** Slides delivered in Hebrew; scripts provided in RU / HE / EN  

| # | Title | Minutes | Key Message |
|---|---|---|---|
| 1 | Title Slide / Hook | 0:30 | The food delivery platform's order engine — 11 Lambdas, 2 state machines, 1 button to production. |
| 2 | Who I Am, My Role | 1:00 | I designed and implemented the entire cloud infrastructure for Order Service: serverless architecture, CI/CD pipeline, security model, and fault tolerance. |
| 3 | System Architecture (One Diagram) | 2:00 | Client → API Gateway → Step Functions #1 (order creation: 4 steps) → PayPal → Step Functions #2 (payment confirmation: 3 steps) → EventBridge. Supabase/Postgres underneath, Secrets Manager for all credentials. |
| 4 | Technology Stack | 1:00 | Python 3.12, AWS Lambda (no frameworks), SQLAlchemy Core, Postgres, Pydantic v2, GitHub Actions with OIDC, Lambda Layer for shared deps. Zero passwords in code, logs, or environment variables. |
| 5 | Order Creation Flow (Sequence Diagram) | 1:30 | POST /orders → Pydantic validation → start_execution → ValidateCart (Menu Service) → ResolveAddress → CreateOrderStep (snapshot items, atomic 3-table write) → CreatePaymentSession (PayPal order). Client gets 202 Accepted. |
| 6 | Payment Confirmation Flow (Sequence Diagram) | 1:30 | PayPal webhook → signature verification → VerifyPayment (capture if APPROVED, match amount/currency) → MarkPaymentResult (idempotent PAID/FAILED) → PublishOrderEvent (EventBridge order.paid). Fully idempotent end-to-end. |
| 7 | The Story: 4 Defects Found in the First End-to-End Payment Run | 2:30 | **None were logic bugs.** All four were at the seams: (1) database user missing `.project-ref` suffix expected by Supabase pooler, (2) PayPal keys present in the secret but invalid values, (3) malformed connection string failing late with unhelpful error, (4) Lambda missing `events:PutEvents` IAM permission. All configuration/ permission failures, all discovered and fixed on 26 July 2026. |
| 8 | Security: Secrets Manager, Least-Privilege IAM, CI Guardrails | 2:00 | SERVICE_SECRET_ARN is the only credential-related env var — the ARN of the secret, never the value. Secrets fetched once per cold start, cached in memory. IAM policies scoped to specific resources (e.g., `states:StartExecution` on one state machine). CI enforces ruff lint + format on every PR; the `python-ci.yml` workflow runs on every push and pull request. |
| 9 | CI/CD: Push to Production in ~3 Minutes | 1:00 | GitHub Actions (OIDC → AWS, no long-lived keys): validate ASL → package (layer + 11 lambdas) → deploy → env vars → API Gateway (CORS + routes) → render ASL with real ARNs → deploy 2 state machines → ORDER_CREATION_SM_ARN → summary. 7 idempotent steps, safe to re-run. |
| 10 | Fault Tolerance (Summary) | 1:00 | 8 documented failure scenarios with automatic recovery paths: DB down → exponential backoff + idempotent retry; PayPal timeout → order persists as PENDING_PAYMENT; Menu Service down → graceful CartInvalidFail; webhook duplicate → ORDER_ALREADY_CAPTURED idempotency; Secrets Manager down → warm Lambdas continue working. Defense in depth: Pydantic → SF Catch → CloudWatch alarm. |
| 11 | Takeaway + What's Next | 1:00 | **Complex systems fail at the seams between components, not inside them.** What's next: JWT authorizer on API Gateway, real cancel_order and get_order_status, Delivery Service inbound event processing, CloudWatch dashboards and alarms. The foundation is production-ready. |

## Timing Verification

| Slide | Seconds |
|---|---|
| 1 | 30 |
| 2 | 60 |
| 3 | 120 |
| 4 | 60 |
| 5 | 90 |
| 6 | 90 |
| 7 | 150 |
| 8 | 120 |
| 9 | 60 |
| 10 | 60 |
| 11 | 60 |
| **Total** | **900 = 15:00** ✅ |
