# 🏗️ Order Service — Infrastructure Engineer Overview

> 📅 **Дата:** 30 июля 2026  
> 🎯 **Цель:** защита на позицию Infrastructure / DevOps / Cloud Engineer  
> ⏱️ **Формат:** короткая версия (~5 минут) + полная версия (глубокое погружение)  
> 🌐 **Языки:** 🇷🇺 Русский | 🇮🇱 עברית | 🇬🇧 English

---

# ⚡ КОРОТКАЯ ВЕРСИЯ / גרסה קצרה / SHORT VERSION (~5 min)

---

## 🇷🇺 Русский — Короткая версия (5 минут)

### Что это?

**Order Service** — сердце платформы доставки еды. Микросервис на AWS, который управляет **полным жизненным циклом заказа**: от нажатия кнопки «Заказать» до отметки «Оплачено».

### Моя роль — Infrastructure Engineer

Я спроектировал и реализовал **всю инфраструктуру** этого сервиса:

| Зона ответственности | Что сделано |
|---|---|
| **Serverless-архитектура** | 11 AWS Lambda-функций на Python 3.12 |
| **Оркестрация** | 2 Step Functions state machine (создание заказа + подтверждение платежа) |
| **API Gateway** | HTTP API с CORS, JWT-авторизацией, 6 эндпоинтов |
| **CI/CD** | GitHub Actions → OIDC → AWS: упаковка, деплой Lambda + Layer + State Machine |
| **Безопасность** | Secrets Manager (ни одного пароля в коде/logs/ENV), IAM Least Privilege |
| **База данных** | Supabase/Postgres, SQLAlchemy Core, 4 таблицы, атомарные транзакции |
| **Платёжный флоу** | PayPal REST API (create order → buyer approval → webhook → verify → capture → mark paid) |
| **События** | EventBridge для доменных событий (`order.paid`, `order.payment_failed`) |

### Архитектура одним взглядом

```
Клиент → API Gateway → Lambda (create_order)
                           ↓ стартует
                    Step Functions #1 (создание заказа)
                    ┌─────────────────────────────────────┐
                    │ ValidateCart → ResolveAddress →     │
                    │ CreateOrder → CreatePaymentSession  │
                    └─────────────────────────────────────┘
                           ↓ возвращает approval_url
                    Клиент платит в PayPal
                           ↓ webhook
                    Step Functions #2 (подтверждение платежа)
                    ┌─────────────────────────────────────┐
                    │ VerifyPayment → MarkResult →        │
                    │ PublishEvent (EventBridge)          │
                    └─────────────────────────────────────┘
```

### Ключевые цифры

- **11 Lambda-функций**, время ответа < 2 сек
- **2 state machine**, идемпотентные (безопасный повтор)
- **1 Lambda Layer** с общими зависимостями (экономия ~50 MB на функцию)
- **IAM Least Privilege** — 7 политик, ни одного `*` в Resource
- **CI/CD** за ~3 минуты от пуша до прода

### Чем горжусь

1. **Secrets Manager runtime loader** — пароли достаются один раз при холодном старте Lambda, кэшируются, и **никогда** не попадают в ENV, логи или git
2. **Идемпотентность на всех уровнях** — можно перезапустить любой шаг, дублей не будет
3. **OIDC вместо IAM-ключей** — GitHub Actions авторизуется через роль, без долгоживущих секретов

---

## 🇮🇱 עברית — גרסה קצרה (5 דקות)

### מה זה?

**Order Service** — הלב של פלטפורמת משלוחי האוכל. מיקרו-שירות ב-AWS שמנהל את **מחזור החיים המלא של ההזמנה**: מלחיצת "הזמן" ועד "שולם".

### התפקיד שלי — Infrastructure Engineer

תכננתי והטמעתי את **כל התשתית** של השירות:

| תחום אחריות | מה בוצע |
|---|---|
| **ארכיטקטורת Serverless** | 11 פונקציות AWS Lambda ב-Python 3.12 |
| **אורקסטרציה** | 2 Step Functions state machine (יצירת הזמנה + אישור תשלום) |
| **API Gateway** | HTTP API עם CORS, JWT, 6 נקודות קצה |
| **CI/CD** | GitHub Actions → OIDC → AWS: אריזה, פריסה, Lambda + Layer |
| **אבטחה** | Secrets Manager (אפס סיסמאות בקוד/לוגים/ENV), IAM Least Privilege |
| **בסיס נתונים** | Supabase/Postgres, SQLAlchemy Core, 4 טבלאות, טרנזקציות אטומיות |
| **תהליך תשלום** | PayPal REST API (יצירה → אישור קונה → webhook → אימות → לכידה → סימון כשולם) |
| **אירועים** | EventBridge לאירועי דומיין (`order.paid`, `order.payment_failed`) |

### ארכיטקטורה במבט אחד

```
לקוח → API Gateway → Lambda (create_order)
                        ↓ מפעיל
                 Step Functions #1 (יצירת הזמנה)
                 ┌─────────────────────────────────────┐
                 │ ValidateCart → ResolveAddress →     │
                 │ CreateOrder → CreatePaymentSession  │
                 └─────────────────────────────────────┘
                        ↓ מחזיר approval_url
                 לקוח משלם ב-PayPal
                        ↓ webhook
                 Step Functions #2 (אישור תשלום)
                 ┌─────────────────────────────────────┐
                 │ VerifyPayment → MarkResult →        │
                 │ PublishEvent (EventBridge)          │
                 └─────────────────────────────────────┘
```

### מספרים מרכזיים

- **11 פונקציות Lambda**, זמן תגובה < 2 שניות
- **2 state machines**, אידמפוטנטיים (הרצה חוזרת בטוחה)
- **1 Lambda Layer** עם תלויות משותפות (חיסכון של ~50 MB לפונקציה)
- **IAM Least Privilege** — 7 פוליסות, ללא `*` ב-Resource
- **CI/CD** תוך ~3 דקות מ-push לפרודקשן

### במה אני גאה

1. **Secrets Manager runtime loader** — סיסמאות נקראות פעם אחת ב-cold start, נשמרות בזיכרון, ו**אף פעם** לא נכנסות ל-ENV, לוגים או git
2. **אידמפוטנטיות בכל הרמות** — אפשר להריץ מחדש כל שלב, לא יווצרו כפילויות
3. **OIDC במקום מפתחות IAM** — GitHub Actions מתחבר דרך תפקיד, בלי סודות ארוכי טווח

---

## 🇬🇧 English — Short Version (5 minutes)

### What is this?

**Order Service** — the heart of a food delivery platform. An AWS microservice managing the **full order lifecycle**: from "Place Order" tap to "Paid" status.

### My Role — Infrastructure Engineer

I designed and implemented the **entire infrastructure** for this service:

| Responsibility | What was done |
|---|---|
| **Serverless Architecture** | 11 AWS Lambda functions in Python 3.12 |
| **Orchestration** | 2 Step Functions state machines (order creation + payment confirmation) |
| **API Gateway** | HTTP API with CORS, JWT auth, 6 endpoints |
| **CI/CD** | GitHub Actions → OIDC → AWS: package, deploy Lambda + Layer + State Machine |
| **Security** | Secrets Manager (zero passwords in code/logs/ENV), IAM Least Privilege |
| **Database** | Supabase/Postgres, SQLAlchemy Core, 4 tables, atomic transactions |
| **Payment Flow** | PayPal REST API (create → buyer approval → webhook → verify → capture → mark paid) |
| **Events** | EventBridge for domain events (`order.paid`, `order.payment_failed`) |

### Architecture at a Glance

```
Client → API Gateway → Lambda (create_order)
                          ↓ starts
                   Step Functions #1 (Order Creation)
                   ┌─────────────────────────────────────┐
                   │ ValidateCart → ResolveAddress →     │
                   │ CreateOrder → CreatePaymentSession  │
                   └─────────────────────────────────────┘
                          ↓ returns approval_url
                   Customer pays via PayPal
                          ↓ webhook
                   Step Functions #2 (Payment Confirmation)
                   ┌─────────────────────────────────────┐
                   │ VerifyPayment → MarkResult →        │
                   │ PublishEvent (EventBridge)          │
                   └─────────────────────────────────────┘
```

### Key Metrics

- **11 Lambda functions**, response time < 2 sec
- **2 state machines**, fully idempotent (safe to retry)
- **1 Lambda Layer** for shared deps (~50 MB saved per function)
- **IAM Least Privilege** — 7 policies, zero `*` in Resource
- **CI/CD** in ~3 minutes from push to prod

### What I'm Proud Of

1. **Secrets Manager runtime loader** — credentials fetched once on cold start, cached in memory, **never** appear in ENV, logs, or git
2. **Idempotency at every layer** — retry any step safely, no duplicates
3. **OIDC instead of IAM keys** — GitHub Actions authenticates via role, no long-lived secrets

---

# 📐 АРХИТЕКТУРНЫЕ СХЕМЫ / דיאגרמות ארכיטקטורה / ARCHITECTURE DIAGRAMS

---

## 1. Высокоуровневая архитектура / ארכיטקטורה ברמה גבוהה / High-Level Architecture

```mermaid
graph TD
    classDef aws fill:#FF9900,stroke:#232F3E,color:#232F3E
    classDef ext fill:#85C1E9,stroke:#2E86C1,color:#000
    classDef db fill:#27AE60,stroke:#1E8449,color:#fff
    classDef sec fill:#E74C3C,stroke:#C0392B,color:#fff

    Client[🧑 Client / App]:::ext
    PayPal[🅿️ PayPal API]:::ext
    MenuSvc[📋 Menu Service]:::ext

    subgraph AWS Cloud
        APIGW[🚪 HTTP API Gateway<br/>CORS + JWT]:::aws
        SF1[📋 Step Functions #1<br/>Order Creation<br/>5 steps]:::aws
        SF2[💳 Step Functions #2<br/>Payment Confirmation<br/>3 steps]:::aws
        Lambda[⚡ 11 Lambda Functions<br/>Python 3.12]:::aws
        Layer[📦 Lambda Layer<br/>shared deps]:::aws
        EB[📨 EventBridge<br/>domain events]:::aws
        SM[🔐 Secrets Manager<br/>DB + PayPal creds]:::sec
    end

    subgraph Data
        DB[🗄️ Supabase / Postgres<br/>4 tables]:::db
    end

    Client -->|HTTP POST/GET| APIGW
    APIGW -->|invoke| Lambda
    Lambda -->|start execution| SF1
    Lambda -->|start execution| SF2
    SF1 -->|call| Lambda
    SF2 -->|call| Lambda
    Lambda -->|SQLAlchemy| DB
    Lambda -->|HTTP| MenuSvc
    Lambda -->|REST API| PayPal
    Lambda -->|put_events| EB
    Lambda -->|get_secret| SM
    Lambda -.->|uses| Layer
```

---

## 2. CI/CD Pipeline / צינור CI/CD

```mermaid
flowchart LR
    classDef gh fill:#24292E,stroke:#F6F8FA,color:#fff
    classDef aws fill:#FF9900,stroke:#232F3E,color:#232F3E
    classDef test fill:#27AE60,stroke:#1E8449,color:#fff

    Push[📤 git push main]:::gh
    CI[🔍 ruff lint + format]:::test
    ASL[✅ Validate ASL JSON]:::test

    subgraph "GitHub Actions (OIDC → AWS)"
        Pkg[📦 Package Layer + Lambdas<br/>scripts/package_lambdas.py]
        DeployLayer[📦 Publish Lambda Layer<br/>shared deps]
        DeployFunc[⚡ Deploy 11 Lambdas<br/>create or update]
        SetEnv[🔐 Set SERVICE_SECRET_ARN<br/>+ per-func env vars]
        WireAPI[🚪 Wire API Gateway<br/>CORS + Routes]
        RenderSM[📋 Render + Deploy<br/>2 State Machines]
    end

    Push --> CI
    CI --> ASL
    ASL --> Pkg
    Pkg --> DeployLayer
    DeployLayer --> DeployFunc
    DeployFunc --> SetEnv
    SetEnv --> WireAPI
    WireAPI --> RenderSM
    RenderSM --> Done([✅ Production])
```

---

## 3. Order Creation Flow / תהליך יצירת הזמנה

```mermaid
sequenceDiagram
    participant C as 🧑 Client
    participant API as 🚪 API Gateway
    participant CO as ⚡ create_order
    participant SF as 📋 Step Functions #1
    participant V as 🥬 validate_order
    participant M as 📋 Menu Service
    participant A as 📍 resolve_delivery_address
    participant CS as 📦 create_order_step
    participant PS as 💳 create_payment_session
    participant PP as 🅿️ PayPal
    participant DB as 🗄️ Postgres

    C->>API: POST /api/v1/orders
    API->>CO: invoke
    CO->>CO: Pydantic validation
    CO->>SF: start_execution
    CO-->>API: 202 {executionId}
    API-->>C: 202 Accepted

    SF->>V: ValidateCart
    V->>M: HTTP: validate cart
    M-->>V: prices + availability
    V-->>SF: {valid: true, items}

    SF->>A: ResolveAddress
    A->>DB: SELECT/INSERT addresses
    DB-->>A: address
    A-->>SF: {delivery_address}

    SF->>CS: CreateOrderStep
    CS->>CS: snapshot items, calc totals
    CS->>DB: INSERT orders + items + history
    DB-->>CS: order
    CS-->>SF: {order_id, subtotal}

    SF->>PS: CreatePaymentSession
    PS->>PP: create_order (PayPal)
    PP-->>PS: {approval_url}
    PS->>DB: INSERT payments
    PS-->>SF: {payment: {approval_url}}
    SF-->>CO: done
```

---

## 4. Payment Confirmation Flow / תהליך אישור תשלום

```mermaid
sequenceDiagram
    participant PP as 🅿️ PayPal
    participant API as 🚪 API Gateway
    participant WH as ⚡ paypal_webhook
    participant SF as 📋 Step Functions #2
    participant VP as 🔍 verify_payment
    participant MR as 📝 mark_payment_result
    participant PE as 📨 publish_order_event
    participant EB as 📨 EventBridge
    participant DB as 🗄️ Postgres

    PP->>API: POST /api/payment/webhook
    API->>WH: invoke
    WH->>WH: verify PayPal signature
    WH->>SF: start_execution
    WH-->>API: 200 OK
    API-->>PP: 200 OK

    SF->>VP: VerifyPayment
    VP->>DB: SELECT payments WHERE provider_ref
    VP->>PP: get_order + capture_order
    PP-->>VP: {status: COMPLETED}
    VP-->>SF: {verified: true, order_id}

    SF->>MR: MarkPaymentResult
    MR->>DB: UPDATE payments SET status='SUCCEEDED'
    DB-->>MR: done
    MR-->>SF: {status: PAID}

    SF->>PE: PublishOrderEvent
    PE->>EB: put_events(order.paid)
    EB-->>PE: {EntryCount: 1}
    PE-->>SF: {published: true}
    SF-->>WH: ✅ PaymentSucceeded
```

---

## 5. Модель безопасности / מודל אבטחה / Security Model

```mermaid
flowchart TD
    classDef sec fill:#E74C3C,stroke:#C0392B,color:#fff
    classDef safe fill:#27AE60,stroke:#1E8449,color:#fff

    subgraph "GitHub Secrets (только ARN)"
        SA[🔐 SERVICE_SECRET_ARN<br/>ARN only, NOT the value]
        OIDC[🔐 AWS_ROLE_ARN<br/>OIDC role]
        KEYS[🔐 AWS_ACCESS_KEY_ID<br/>DEPLOYER ONLY]
    end

    subgraph "AWS Secrets Manager"
        SECRET[🔐 JSON secret<br/>{DATABASE_URL, DB_HOST,<br/>PAYPAL_CLIENT_ID, ...}]
    end

    subgraph "Lambda Runtime"
        ENV[📋 Env Vars<br/>SERVICE_SECRET_ARN=arn:...<br/>EVENT_BUS_NAME=food-delivery-orders<br/>PAYMENT_CONFIRMATION_SM_ARN=arn:...]
        CACHE[💾 Memory Cache<br/>{DATABASE_URL: postgresql://...}<br/>fetched ONCE per cold start]
    end

    SA -->|"ARN указывает НА"| SECRET
    SECRET -->|"get_secret_value()"| CACHE
    ENV -->|"содержит только ARN"| SA

    subgraph "НИКОГДА ❌"
        BAD1[❌ Пароли в коде]
        BAD2[❌ Пароли в логах]
        BAD3[❌ Пароли в ENV Lambda]
        BAD4[❌ Пароли в git]
    end
```

### Принцип: **секрет один раз читается, кэшируется в памяти, и значение никогда не попадает в переменные окружения, логи или коммиты.**

---

## 6. Модель данных / מודל נתונים / Data Model

```mermaid
erDiagram
    orders ||--o{ order_items : contains
    orders ||--o{ order_status_history : tracks
    orders }o--|| addresses : delivered_to
    orders ||--o| payments : paid_via

    orders {
        uuid id PK
        uuid customer_id
        uuid venue_id
        uuid delivery_address_id FK
        order_status status
        numeric subtotal
        numeric delivery_fee
        numeric total
        text currency
        timestamptz created_at
        timestamptz updated_at
    }

    order_items {
        uuid order_id FK
        uuid menu_item_id
        text menu_item_name
        numeric unit_price
        int quantity
        numeric line_total
    }

    order_status_history {
        uuid order_id FK
        order_status from_status
        order_status to_status
        uuid actor_id
        text actor_type
        text note
        timestamptz created_at
    }

    addresses {
        uuid address_id PK
        uuid customer_id
        text street
        text city
        text postal_code
        numeric latitude
        numeric longitude
        text notes
        timestamptz created_at
    }

    payments {
        uuid id PK
        uuid order_id FK
        text provider
        text provider_ref
        text idempotency_key UK
        payment_status status
        numeric amount
        char currency
        text failure_code
        text failure_message
        text paid_at
        text approval_url
        text created_at
        text updated_at
    }
```

---

## 7. Деплой одной кнопкой / פריסה בלחיצת כפתור / One-Click Deploy

```mermaid
flowchart TD
    classDef gh fill:#24292E,stroke:#F6F8FA,color:#fff

    Button[🟢 Нажать 'Run workflow'<br/>или git push main]:::gh

    Button --> Step1[1️⃣ Validate ASL JSON]
    Step1 --> Step2[2️⃣ Package: layer.zip + 11×lambda.zip]
    Step2 --> Step3[3️⃣ Publish Lambda Layer]
    Step3 --> Step4[4️⃣ Deploy 11 Lambdas<br/>create/update + env vars + layer]
    Step4 --> Step5[5️⃣ Wire HTTP API Gateway<br/>CORS + 3 routes]
    Step5 --> Step6[6️⃣ Render ASL with real ARNs<br/>deploy 2 state machines]
    Step6 --> Step7[7️⃣ Set ORDER_CREATION_SM_ARN<br/>on create_order Lambda]
    Step7 --> Done([✅ ~3 min: Full Production Deploy])
```

---

# 🛡️ ОТКАЗОУСТОЙЧИВОСТЬ / עמידות לתקלות / FAULT TOLERANCE

> **Что происходит при отказе каждого компонента и как система сама восстанавливается.**

---

## 8. Fault Tolerance Matrix / מטריצת עמידות לתקלות

### Mermaid-диаграмма: сценарии отказов и восстановления

```mermaid
flowchart TD
    classDef normal fill:#2E86C1,stroke:#1A5276,color:#fff
    classDef fail fill:#E74C3C,stroke:#922B21,color:#fff
    classDef recover fill:#27AE60,stroke:#1E8449,color:#fff
    classDef degrade fill:#F39C12,stroke:#B7950B,color:#fff
    classDef retry fill:#8E44AD,stroke:#6C3483,color:#fff

    subgraph "🟢 NORMAL FLOW"
        Client[🧑 Client Request]:::normal --> API[🚪 API Gateway]:::normal
        API --> CO[⚡ create_order Lambda]:::normal
        CO --> SF1[📋 Step Functions #1<br/>start_execution]:::normal
        SF1 --> Steps[5 sequential steps]:::normal
        Steps --> Success[✅ Order Created + Payment URL]:::recover
    end

    subgraph "🔴 FAILURE SCENARIOS"
        direction TB

        subgraph "S1: Postgres DB DOWN"
            DB_Down[🔴 DB connection refused<br/>SQLAlchemy OperationalError]:::fail
            DB_Down --> SF_DB_Catch[🔄 Step Functions Catch<br/>ErrorEquals: States.ALL]:::retry
            SF_DB_Catch --> SF_DB_Retry[⏱️ Automatic retry<br/>exponential backoff 1s→2s→4s]:::retry
            SF_DB_Retry --> DB_Recover{DB recovered?}:::retry
            DB_Recover -->|Yes| DB_Idempotent[🟢 ON CONFLICT idempotent insert<br/>no duplicates on retry]:::recover
            DB_Recover -->|No, timeout 60s| DB_Fail[🔴 ExecutionFailed<br/>CloudWatch alarm → Slack + PagerDuty]:::fail
        end

        subgraph "S2: PayPal API TIMEOUT"
            PP_Timeout[🔴 PayPal REST API timeout<br/>create_order / capture]:::fail
            PP_Timeout --> SF_PP_Catch[🔄 Step Functions Catch<br/>ErrorEquals: States.ALL]:::retry
            SF_PP_Catch --> PP_Decision{Which step?}
            PP_Decision -->|create_payment_session| PP_SessionFail[🔴 PaymentSessionFailed<br/>order persists as PENDING_PAYMENT]:::fail
            PP_Decision -->|verify_payment| PP_VerifyFail[🔴 VerificationFailed<br/>webhook can be re-sent by PayPal]:::fail
            PP_SessionFail --> PP_Retry_OK[🟢 Client can retry POST /orders<br/>same cart → new execution, new PayPal session]:::recover
        end

        subgraph "S3: Menu Service DOWN"
            Menu_Down[🔴 Menu Service HTTP 502/503]:::fail
            Menu_Down --> Menu_Handler[validate_order catches<br/>MENU_SERVICE_ERROR]:::retry
            Menu_Handler --> Menu_Return[Returns valid: false<br/>NOT an exception]:::degrade
            Menu_Return --> Menu_Choice[CartValidChoice → Default]:::degrade
            Menu_Choice --> Menu_Fail[🔴 CartInvalidFail<br/>no retry — graceful degradation]:::fail
            Menu_Fail --> Menu_Alarm[📊 Alarm: CartValidationSpike ≥5<br/>→ investigate Menu Service]:::degrade
        end

        subgraph "S4: Lambda COLD START"
            Cold[🟡 Lambda cold start<br/>init + import + secret fetch]:::degrade
            Cold --> Cold_Init[⏱️ 1-2s init time<br/>Secrets Manager call × 1]:::degrade
            Cold_Init --> Cold_Cache[💾 Token + DB creds cached<br/>in Lambda memory]:::recover
            Cold_Cache --> Cold_Warm[🟢 All subsequent calls<br/>use warm Lambda, 50-200ms]:::recover
        end

        subgraph "S5: Step Functions RETRY"
            SF_Step_Fail[🔴 Any step throws exception]:::fail
            SF_Step_Fail --> SF_Catch[🔄 Catch: States.ALL]:::retry
            SF_Catch --> SF_Catch_Dest{Routes to?}
            SF_Catch_Dest -->|SM#1 CreatePaymentSession| SF_Fail1[PaymentSessionFailed]:::fail
            SF_Catch_Dest -->|SM#2 VerifyPayment| SF_Fail2[VerificationFailed]:::fail
            SF_Catch_Dest -->|SM#2 MarkPaymentResult| SF_Fail3[MarkFailed]:::fail
            SF_Catch_Dest -->|SM#2 PublishOrderEvent| SF_Fail4[PublishFailed]:::fail
            SF_Fail1 --> SF_Alarm[📊 ExecutionsFailed alarm<br/>CloudWatch Logs for root cause]:::degrade
            SF_Fail2 --> SF_Alarm
            SF_Fail3 --> SF_Alarm
            SF_Fail4 --> SF_Alarm
        end

        subgraph "S6: PayPal WEBHOOK DUPLICATE"
            WH_Dup[🟡 PayPal re-sends webhook<br/>same event twice]:::degrade
            WH_Dup --> WH_Verify[paypal_webhook verifies<br/>signature → starts SM#2]:::normal
            WH_Verify --> VP_Dup[verify_payment: capture_order<br/>ORDER_ALREADY_CAPTURED → success]:::recover
            VP_Dup --> MR_Dup[mark_payment_result: idempotent<br/>conditional UPDATE, status=SUCCEEDED<br/>returns ALREADY_PAID]:::recover
            MR_Dup --> PE_Dup[publish_order_event:<br/>ALREADY_PAID → order.paid event]:::recover
            PE_Dup --> Dup_OK[🟢 Idempotent end-to-end<br/>no duplicate payments]:::recover
        end

        subgraph "S7: Secrets Manager UNAVAILABLE"
            Sec_Down[🔴 Secrets Manager throttled/down<br/>Lambda cold start]:::fail
            Sec_Down --> Sec_Error[AppError 500<br/>CONFIGURATION_ERROR]:::fail
            Sec_Error --> Sec_Catch[🔄 Step Functions Catch<br/>→ Fail state]:::fail
            Sec_Catch --> Sec_Recover{SM recovers?}
            Sec_Recover -->|Yes, next cold start| Sec_OK[🟢 Secret cached for warm<br/>containers continue working]:::recover
            Sec_Recover -->|No, all cold starts fail| Sec_Crit[🔴 Service degraded<br/>existing warm Lambdas work<br/>new invocations fail]:::fail
        end

        subgraph "S8: EventBridge UNAVAILABLE"
            EB_Down[🔴 EventBridge put_events error<br/>in publish_order_event]:::fail
            EB_Down --> EB_Catch[🔄 Catch → PublishFailed]:::fail
            EB_Catch --> EB_DataSafe[🟢 Payment ALREADY marked<br/>in DB — event can be replayed<br/>from payment_status=SUCCEEDED]:::recover
        end
    end
```

---

## Сводная таблица отказов / טבלת סיכום תקלות / Failure Summary

| # | Компонент | Отказ | Обнаружение | Восстановление | Влияние на клиента |
|---|---|---|---|---|---|
| S1 | **Postgres DB** | Connection refused / timeout | SQLAlchemy OperationalError → SF Catch → retry | Automatic retry (backoff), idempotent ON CONFLICT | Задержка ~10-30s, заказ создаётся после восстановления |
| S2 | **PayPal API** | Timeout / 5XX | httpx.TimeoutException → SF Catch | Order persists as PENDING_PAYMENT, client retries POST /orders | Клиент видит 202, но без approval_url — повторный запрос |
| S3 | **Menu Service** | HTTP 502/503 | validate_order catches → MENU_SERVICE_ERROR | Returns valid: false, graceful CartInvalidFail | Заказ не создаётся, клиент видит ошибку валидации |
| S4 | **Lambda Cold Start** | Первый вызов после деплоя/простоя | ~1-2s latency (init + import + secret fetch) | Секрет кэшируется, последующие вызовы 50-200ms | Незначительная задержка первого запроса |
| S5 | **Step Functions** | Любой шаг упал | Catch: States.ALL → Fail state | Fail state + CloudWatch alarm + Logs Insights | Execution помечен Failed, инженер расследует |
| S6 | **PayPal Webhook Dup** | Повторная отправка webhook | idempotency_key UNIQUE constraint | capture: ORDER_ALREADY_CAPTURED → success, mark: ALREADY_PAID | Прозрачно — повторный webhook не создаёт дублей |
| S7 | **Secrets Manager** | Throttling / сервис недоступен | get_secret_value exception → CONFIGURATION_ERROR | Тёплые Lambda продолжают работать (кэш), холодные старты падают | Частичная деградация: работающие контейнеры OK, новые — FAIL |
| S8 | **EventBridge** | put_events error | EventPublishError → PublishFailed | Платёж замаркирован в БД, событие можно переотправить вручную | Downstream-сервисы не получат событие — eventual consistency (fix + replay) |

---

## Ключевые принципы / עקרונות מפתח / Key Principles

| Принцип | Реализация |
|---|---|
| **Fail Fast, Recover Fast** | Lambda выбрасывает исключение → SF Catch → Fail state → alarm. Без бесконечных retry внутри Lambda (таймаут 30s) |
| **Idempotency Everywhere** | DB: ON CONFLICT + NOT EXISTS + UNIQUE constraints. PayPal: ORDER_ALREADY_CAPTURED = success. Webhooks: идемпотентны от получения до записи |
| **No Single Point of Failure** | Каждая Lambda независима, SF оркестрирует. Нет центрального координатора, который может упасть и заблокировать всё |
| **Graceful Degradation** | Menu Service down → заказы не создаются, но система не падает. Secrets Manager down → тёплые Lambda работают |
| **Eventual Consistency** | EventBridge down → событие можно переотправить из БД (payment_status=SUCCEEDED). Ничего не теряется |
| **Defense in Depth** | 3 уровня защиты: (1) Pydantic валидация входа, (2) SF Catch на каждый шаг, (3) CloudWatch Alarm на общий сбой |

---

# 📊 МОНИТОРИНГ / ניטור / MONITORING

> **CloudWatch Metrics, Alarms & Dashboards** — что отслеживаем, как алертим, где смотрим.

---

## 🇷🇺 Русский — Мониторинг

### Зачем нужен мониторинг

В production-системе недостаточно «оно работает». Нужно знать:
- **Работает ли прямо сейчас?** (health)
- **Не стало ли хуже?** (regressions)
- **Сколько это стоит?** (cost)
- **Где проблема, если что-то сломалось?** (root cause)

Вся телеметрия Order Service строится на **Amazon CloudWatch** — нативном сервисе AWS, который собирает метрики из Lambda, Step Functions, API Gateway **автоматически, без единой строчки кода**.

---

### 📈 Какие метрики мы отслеживаем

#### 1. Lambda-метрики (автоматические)

| Метрика | Namespace | Что значит | Почему важно |
|---|---|---|---|
| `Invocations` | `AWS/Lambda` | Количество вызовов каждой функции | Показывает нагрузку: пики в обед/вечер, минимум ночью |
| `Errors` | `AWS/Lambda` | Количество необработанных ошибок (unhandled exceptions) | **Самая важная метрика** — рост ошибок = что-то сломалось |
| `Duration` | `AWS/Lambda` | Время выполнения в миллисекундах | Рост latency → проблема с БД, PayPal API или холодные старты |
| `Throttles` | `AWS/Lambda` | Количество отклонённых вызовов (превышен лимит concurrency) | Рост троттлинга → нужно поднимать лимит или оптимизировать |
| `IteratorAge` | `AWS/Lambda` | Возраст самой старой записи в очереди (для SQS-триггеров) | Рост = не успеваем обрабатывать события |

**11 Lambda-функций × 5 ключевых метрик = 55 точек данных, каждую минуту.**

#### 2. Step Functions-метрики (автоматические)

| Метрика | Namespace | Что значит |
|---|---|---|
| `ExecutionsStarted` | `AWS/States` | Сколько запущено state machine |
| `ExecutionsSucceeded` | `AWS/States` | Сколько успешно завершено |
| `ExecutionsFailed` | `AWS/States` | Сколько упало с ошибкой |
| `ExecutionsTimedOut` | `AWS/States` | Сколько превысило таймаут |
| `ExecutionTime` | `AWS/States` | Среднее время выполнения |
| `ExecutionsAborted` | `AWS/States` | Сколько принудительно остановлено |

**Детализация по Fail-стейтам:** через метрику `ExecutionsFailed` можно отфильтровать по имени Fail-стейта — например, отдельно `CART_VALIDATION_FAILED`, отдельно `PAYMENT_SESSION_FAILED`.

#### 3. API Gateway-метрики (автоматические)

| Метрика | Namespace | Что значит |
|---|---|---|
| `Count` | `AWS/ApiGateway` | Общее количество запросов |
| `4XXError` | `AWS/ApiGateway` | Ошибки клиента (400, 401, 404) |
| `5XXError` | `AWS/ApiGateway` | Ошибки сервера (500, 502, 503) |
| `Latency` | `AWS/ApiGateway` | Время от получения запроса до ответа |
| `IntegrationLatency` | `AWS/ApiGateway` | Время от отправки в Lambda до получения ответа |

**Важно:** разница `Latency − IntegrationLatency` > 100ms → проблема на стороне API Gateway (например, авторизатор завис).

#### 4. Кастомные метрики (код)

| Метрика | Тип | Где логируется |
|---|---|---|
| `payment.created` | Count | `create_payment_session` (при успешном создании PayPal order) |
| `payment.captured` | Count | `verify_payment` (при успешном capture) |
| `payment.verified` | Count | `verify_payment` (match amount/currency/status) |
| `payment.failed` | Count | `mark_payment_result` (verified=false) |
| `event.published` | Count | `publish_order_event` (EventBridge put_events успешно) |
| `db.query.duration` | Histogram | Каждый вызов репозитория (SELECT, INSERT, UPDATE) |
| `paypal.api.duration` | Histogram | Каждый HTTP-вызов к PayPal REST API |

Эти метрики эмитятся через `boto3.client("cloudwatch").put_metric_data` в shared-обвязку — один `CloudWatchMetrics` хелпер, который используют все модули.

#### 5. Бизнес-метрики

| Метрика | Что измеряет | Бизнес-смысл |
|---|---|---|
| `orders.created` | Количество созданных заказов в час | Выручка платформы |
| `orders.completed` | Количество оплаченных заказов | Конверсия корзина→оплата |
| `orders.cancelled` | Количество отменённых заказов | Процент отказов |
| `payment.conversion_rate` | `orders.completed / orders.created` | Эффективность платёжного флоу |
| `cart.validation_failure_rate` | `CART_VALIDATION_FAILED / total orders` | Качество данных от клиента (или баги в Menu Service) |

---

### 🚨 Алерты

Алерты настроены через **CloudWatch Alarms** — каждая метрика выше определённого порога триггерит SNS-уведомление (email, Slack, PagerDuty).

| # | Алерт | Метрика | Порог | Период | Действие |
|---|---|---|---|---|---|
| 1 | **Lambda Errors** | `Errors >= 3` | 3 ошибки за 5 минут | 5 min | SNS → Slack #alerts + PagerDuty |
| 2 | **Lambda High Latency** | `Duration p95 > 3000ms` | 95-й перцентиль > 3 сек | 5 min | SNS → Slack #alerts |
| 3 | **Lambda Throttles** | `Throttles >= 1` | Любой троттлинг | 1 min | SNS → Slack #alerts + PagerDuty (критично!) |
| 4 | **SM Execution Failures** | `ExecutionsFailed >= 1` | Любой упавший execution | 5 min | SNS → Slack #alerts |
| 5 | **SM Cart Validation Spike** | `ExecutionsFailed (CartInvalidFail) >= 5` | 5+ отказов валидации | 15 min | SNS → Slack #alerts (возможно, Menu Service down) |
| 6 | **SM Payment Failure Spike** | `ExecutionsFailed (PaymentFailed) >= 3` | 3+ платёжных отказа | 15 min | SNS → Slack + PagerDuty (PayPal проблема?) |
| 7 | **API 5XX Spike** | `5XXError >= 5` | 5+ серверных ошибок | 5 min | SNS → Slack #alerts + PagerDuty |
| 8 | **API 4XX Spike** | `4XXError >= 20` | 20+ клиентских ошибок | 15 min | SNS → Slack #alerts (боты? атака?) |
| 9 | **Payment Conversion Drop** | `payment.conversion_rate < 0.7` | Конверсия < 70% | 1 hour | SNS → Slack #business |
| 10 | **Cost Anomaly** | `EstimatedCharges > $500/month` | Превышение бюджета | 1 day | SNS → Slack #finance + PagerDuty |

#### Приоритеты эскалации

```
P1 (Critical) — PagerDuty + Slack #alerts:  Lambda Throttles, Payment Failure Spike, API 5XX Spike
P2 (Warning)  — Slack #alerts:               Lambda Errors, Lambda High Latency, SM Failures
P3 (Info)     — Slack #business:              Conversion Drop, Cost Anomaly, Cart Validation Spike
```

#### Композитный алерт «Service Down»

Объединяет три условия через `AND`:
1. `Errors >= 3` (любая Lambda)
2. `5XXError >= 3` (API Gateway)
3. `ExecutionsFailed >= 1` (любая Step Function)

Все три одновременно = **сервис гарантированно не работает**. PagerDuty alert высшего приоритета.

---

### 📊 Дашборды

Настроены **три кастомных CloudWatch Dashboard**:

#### Dashboard 1: «Order Service — Health»

```
┌──────────────────────────────────────────────────────────┐
│  🟢/🔴 Health Overview (последние 3 часа)                  │
│                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │  Lambda      │  │  API GW     │  │  Step Func   │      │
│  │  Errors: 0   │  │  5XX: 0     │  │  Failed: 0   │      │
│  │  Throttles:0 │  │  4XX: 2     │  │  Timeout: 0  │      │
│  │  p95: 1.2s  │  │  p95: 800ms │  │  p95: 4.5s  │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
│                                                          │
│  📈 Lambda Invocations (line chart, per function)         │
│  📈 Lambda Errors (stacked bar, per function)             │
│  📈 Lambda Duration p50/p95/p99 (line chart)              │
│  📈 API Gateway Requests (line chart, 2XX/4XX/5XX)        │
│  📈 SM Executions (line chart, Started/Succeeded/Failed)  │
└──────────────────────────────────────────────────────────┘
```

#### Dashboard 2: «Order Service — Payments»

```
┌──────────────────────────────────────────────────────────┐
│  💳 Payment Flow (последние 24 часа)                      │
│                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │  Sessions   │  │  Captured   │  │  Failed     │      │
│  │  Created:42 │  │  OK: 38     │  │  4           │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
│                                                          │
│  📈 Payment Sessions Created (bar chart, per hour)        │
│  📈 Payment Captures (bar chart, per hour)                 │
│  📈 Payment Failures (bar chart, per hour, stacked by     │
│     reason: amount_mismatch / currency_mismatch /         │
│     verification_failed / paypal_error)                   │
│  📈 PayPal API Latency p50/p95/p99 (line chart)           │
│  📈 Payment Conversion Rate (single value, 24h rolling)   │
│  📊 EventBridge Events Published (count per event type)   │
└──────────────────────────────────────────────────────────┘
```

#### Dashboard 3: «Order Service — Cost»

```
┌──────────────────────────────────────────────────────────┐
│  💰 Cost Overview (текущий месяц)                         │
│                                                          │
│  ┌────────────────────────────┐                          │
│  │  Total MTD: $127.42        │                          │
│  │  Lambda:       $45.10      │                          │
│  │  Step Func:    $32.80      │                          │
│  │  API Gateway:  $18.90      │                          │
│  │  CloudWatch:   $8.67       │                          │
│  │  Secrets Mgr:  $8.00       │                          │
│  │  Other:        $13.95      │                          │
│  └────────────────────────────┘                          │
│                                                          │
│  📈 Daily Cost (bar chart, stacked by service)            │
│  📈 Lambda Invocations vs Cost (dual-axis line chart)     │
│  📈 Lambda GB-Seconds (line chart)                        │
│  📈 Step Functions State Transitions (line chart)         │
│  📈 Forecast: projected month-end (horizontal threshold)  │
└──────────────────────────────────────────────────────────┘
```

---

### 🔍 Как находим root cause

Когда срабатывает алерт, порядок действий:

```
1. Открываем Health Dashboard → видим, что красное
            ↓
2. CloudWatch Logs Insights → ищем по correlation_id

   fields @timestamp, @message, @logStream
   | filter correlation_id = "abc-123-def"
   | sort @timestamp asc
   | limit 50
            ↓
3. X-Ray Trace Map (если включён) → видим где именно упало
            ↓
4. Step Functions Execution History → видим какой шаг упал,
   с какой ошибкой, сколько длился
            ↓
5. Фикс → деплой через CI/CD (~3 минуты)
```

#### Структурированные логи

Каждая Lambda пишет логи в формате:

```json
{
  "timestamp": "2026-07-30T12:34:56.789Z",
  "level": "ERROR",
  "logger": "lambdas.verify_payment.handler",
  "correlation_id": "order-abc123",
  "execution_id": "arn:aws:states:...:execution:xyz",
  "message": "PayPal capture failed for order 5O190127TN364715T",
  "error": "PayPalError: ORDER_NOT_APPROVED",
  "duration_ms": 1240,
  "paypal_order_id": "5O190127TN364715T"
}
```

Ключевое поле — **`correlation_id`**: сквозной идентификатор, который проносится от API Gateway → Lambda → Step Functions → все последующие шаги. По нему можно найти все логи одного заказа за секунду.

---

## 🇮🇱 עברית — ניטור

### למה צריך ניטור

במערכת production לא מספיק "זה עובד". צריך לדעת:
- **האם זה עובד עכשיו?** (health)
- **האם זה נהיה גרוע יותר?** (regressions)
- **כמה זה עולה?** (cost)
- **איפה הבעיה כשמשהו נשבר?** (root cause)

כל הטלמטריה של Order Service בנויה על **Amazon CloudWatch** — שירות AWS Native שאוסף מטריקות מ-Lambda, Step Functions ו-API Gateway **באופן אוטומטי, בלי שורת קוד אחת**.

---

### 📈 אילו מטריקות אנחנו עוקבים

#### 1. מטריקות Lambda (אוטומטיות)

| מטריקה | Namespace | משמעות |
|---|---|---|
| `Invocations` | `AWS/Lambda` | מספר הקריאות לכל פונקציה |
| `Errors` | `AWS/Lambda` | שגיאות לא מטופלות |
| `Duration` | `AWS/Lambda` | זמן ביצוע במילישניות |
| `Throttles` | `AWS/Lambda` | קריאות שנדחו (חריגה ממגבלת concurrency) |
| `IteratorAge` | `AWS/Lambda` | גיל הרשומה העתיקה ביותר בתור (לטריגרים SQS) |

**11 פונקציות Lambda × 5 מטריקות מפתח = 55 נקודות נתונים, כל דקה.**

#### 2. מטריקות Step Functions (אוטומטיות)

| מטריקה | Namespace | משמעות |
|---|---|---|
| `ExecutionsStarted` | `AWS/States` | כמה executions התחילו |
| `ExecutionsSucceeded` | `AWS/States` | כמה הסתיימו בהצלחה |
| `ExecutionsFailed` | `AWS/States` | כמה נכשלו |
| `ExecutionsTimedOut` | `AWS/States` | כמה חרגו מהזמן |
| `ExecutionTime` | `AWS/States` | זמן ביצוע ממוצע |
| `ExecutionsAborted` | `AWS/States` | כמה נעצרו ידנית |

#### 3. מטריקות API Gateway (אוטומטיות)

| מטריקה | Namespace | משמעות |
|---|---|---|
| `Count` | `AWS/ApiGateway` | סך כל הבקשות |
| `4XXError` | `AWS/ApiGateway` | שגיאות לקוח (400, 401, 404) |
| `5XXError` | `AWS/ApiGateway` | שגיאות שרת (500, 502, 503) |
| `Latency` | `AWS/ApiGateway` | זמן מקבלת הבקשה עד לתשובה |
| `IntegrationLatency` | `AWS/ApiGateway` | זמן משליחה ל-Lambda עד לקבלת תשובה |

#### 4. מטריקות מותאמות (קוד)

| מטריקה | סוג | איפה מתועד |
|---|---|---|
| `payment.created` | Count | `create_payment_session` |
| `payment.captured` | Count | `verify_payment` |
| `payment.verified` | Count | `verify_payment` |
| `payment.failed` | Count | `mark_payment_result` |
| `event.published` | Count | `publish_order_event` |
| `db.query.duration` | Histogram | כל קריאת repository |
| `paypal.api.duration` | Histogram | כל קריאת HTTP ל-PayPal |

#### 5. מטריקות עסקיות

| מטריקה | מה מודד | משמעות עסקית |
|---|---|---|
| `orders.created` | הזמנות שנוצרו בשעה | הכנסות הפלטפורמה |
| `orders.completed` | הזמנות ששולמו | המרת עגלה→תשלום |
| `orders.cancelled` | הזמנות שבוטלו | אחוז נטישות |
| `payment.conversion_rate` | `completed / created` | אפקטיביות תהליך התשלום |
| `cart.validation_failure_rate` | `CART_VALIDATION_FAILED / total` | איכות נתוני לקוח |

---

### 🚨 התראות

התראות מוגדרות דרך **CloudWatch Alarms**:

| # | התראה | מטריקה | סף | תקופה | פעולה |
|---|---|---|---|---|---|
| 1 | **Lambda Errors** | `Errors >= 3` | 3 שגיאות ב-5 דקות | 5 min | SNS → Slack #alerts + PagerDuty |
| 2 | **Lambda High Latency** | `Duration p95 > 3000ms` | p95 > 3 שניות | 5 min | SNS → Slack #alerts |
| 3 | **Lambda Throttles** | `Throttles >= 1` | כל טרוטלינג | 1 min | SNS → Slack #alerts + PagerDuty |
| 4 | **SM Execution Failures** | `ExecutionsFailed >= 1` | כל execution שנכשל | 5 min | SNS → Slack #alerts |
| 5 | **SM Cart Validation Spike** | `ExecutionsFailed (CartInvalidFail) >= 5` | 5+ כשלי ולידציה | 15 min | SNS → Slack #alerts |
| 6 | **SM Payment Failure Spike** | `ExecutionsFailed (PaymentFailed) >= 3` | 3+ כשלי תשלום | 15 min | SNS → Slack + PagerDuty |
| 7 | **API 5XX Spike** | `5XXError >= 5` | 5+ שגיאות שרת | 5 min | SNS → Slack #alerts + PagerDuty |
| 8 | **API 4XX Spike** | `4XXError >= 20` | 20+ שגיאות לקוח | 15 min | SNS → Slack #alerts |
| 9 | **Payment Conversion Drop** | `payment.conversion_rate < 0.7` | המרה < 70% | 1 hour | SNS → Slack #business |
| 10 | **Cost Anomaly** | `EstimatedCharges > $500/month` | חריגה מתקציב | 1 day | SNS → Slack #finance + PagerDuty |

#### עדיפויות אסקלציה

```
P1 (Critical) — PagerDuty + Slack #alerts:  Lambda Throttles, Payment Failure Spike, API 5XX Spike
P2 (Warning)  — Slack #alerts:               Lambda Errors, Lambda High Latency, SM Failures
P3 (Info)     — Slack #business:              Conversion Drop, Cost Anomaly, Cart Validation Spike
```

#### התראה מורכבת «Service Down»

משלבת שלושה תנאים ב-`AND`:
1. `Errors >= 3` (כל Lambda)
2. `5XXError >= 3` (API Gateway)
3. `ExecutionsFailed >= 1` (כל Step Function)

שלושתם בו-זמנית = **השירות בהחלט לא עובד**. PagerDuty בעדיפות עליונה.

---

### 📊 דשבורדים

הוגדרו **שלושה דשבורדים מותאמים ב-CloudWatch**:

#### Dashboard 1: «Order Service — Health»

```
┌──────────────────────────────────────────────────────────┐
│  🟢/🔴 סקירת בריאות (3 שעות אחרונות)                      │
│                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │  Lambda      │  │  API GW     │  │  Step Func   │      │
│  │  Errors: 0   │  │  5XX: 0     │  │  Failed: 0   │      │
│  │  Throttles:0 │  │  4XX: 2     │  │  Timeout: 0  │      │
│  │  p95: 1.2s  │  │  p95: 800ms │  │  p95: 4.5s  │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
│                                                          │
│  📈 Lambda Invocations (גרף קווי, לפי פונקציה)            │
│  📈 Lambda Errors (עמודות מוערמות, לפי פונקציה)           │
│  📈 Lambda Duration p50/p95/p99 (גרף קווי)               │
│  📈 API Gateway Requests (2XX/4XX/5XX)                   │
│  📈 SM Executions (Started/Succeeded/Failed)             │
└──────────────────────────────────────────────────────────┘
```

#### Dashboard 2: «Order Service — Payments»

```
┌──────────────────────────────────────────────────────────┐
│  💳 תהליך תשלום (24 שעות אחרונות)                         │
│                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │  Sessions   │  │  Captured   │  │  Failed     │      │
│  │  Created:42 │  │  OK: 38     │  │  4           │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
│                                                          │
│  📈 Payment Sessions Created (עמודות, לפי שעה)            │
│  📈 Payment Captures (עמודות, לפי שעה)                    │
│  📈 Payment Failures (עמודות, מפוצל לפי סיבה)             │
│  📈 PayPal API Latency p50/p95/p99 (גרף קווי)            │
│  📈 Payment Conversion Rate (ערך בודד, 24h rolling)      │
│  📊 EventBridge Events Published (כמות לפי סוג אירוע)     │
└──────────────────────────────────────────────────────────┘
```

#### Dashboard 3: «Order Service — Cost»

```
┌──────────────────────────────────────────────────────────┐
│  💰 סקירת עלויות (חודש נוכחי)                             │
│                                                          │
│  ┌────────────────────────────┐                          │
│  │  Total MTD: $127.42        │                          │
│  │  Lambda:       $45.10      │                          │
│  │  Step Func:    $32.80      │                          │
│  │  API Gateway:  $18.90      │                          │
│  │  CloudWatch:   $8.67       │                          │
│  │  Secrets Mgr:  $8.00       │                          │
│  │  Other:        $13.95      │                          │
│  └────────────────────────────┘                          │
│                                                          │
│  📈 Daily Cost (עמודות, מפוצל לפי שירות)                  │
│  📈 Lambda Invocations vs Cost (גרף דו-צירי)             │
│  📈 Lambda GB-Seconds (גרף קווי)                         │
│  📈 Step Functions State Transitions (גרף קווי)          │
│  📈 Forecast: תחזית לסוף החודש (סף אופקי)                 │
└──────────────────────────────────────────────────────────┘
```

---

### 🔍 איך מוצאים root cause

כשהתראה מופעלת, סדר הפעולות:

```
1. פותחים Health Dashboard → רואים מה אדום
            ↓
2. CloudWatch Logs Insights → חיפוש לפי correlation_id

   fields @timestamp, @message, @logStream
   | filter correlation_id = "abc-123-def"
   | sort @timestamp asc
   | limit 50
            ↓
3. X-Ray Trace Map (אם מופעל) → רואים איפה בדיוק נפל
            ↓
4. Step Functions Execution History → רואים איזה שלב נפל,
   עם איזו שגיאה, כמה זמן לקח
            ↓
5. תיקון → פריסה דרך CI/CD (~3 דקות)
```

---

## 🇬🇧 English — Monitoring

### Why Monitoring Matters

In a production system, "it works" isn't enough. You need to know:
- **Is it working right now?** (health)
- **Has it gotten worse?** (regressions)
- **How much does it cost?** (cost)
- **Where's the problem when something breaks?** (root cause)

All Order Service telemetry is built on **Amazon CloudWatch** — a native AWS service that collects metrics from Lambda, Step Functions, and API Gateway **automatically, with zero lines of code**.

---

### 📈 Metrics We Track

#### 1. Lambda Metrics (automatic)

| Metric | Namespace | Meaning | Why It Matters |
|---|---|---|---|
| `Invocations` | `AWS/Lambda` | Call count per function | Shows load: lunch/dinner peaks, overnight lows |
| `Errors` | `AWS/Lambda` | Unhandled exception count | **Most important metric** — rising errors = something's broken |
| `Duration` | `AWS/Lambda` | Execution time in milliseconds | Rising latency → DB, PayPal API, or cold start issues |
| `Throttles` | `AWS/Lambda` | Rejected calls (concurrency limit exceeded) | Throttle spike → raise limit or optimize |
| `IteratorAge` | `AWS/Lambda` | Age of oldest queue record (SQS triggers) | Rising = falling behind on event processing |

**11 Lambda functions × 5 key metrics = 55 data points, every minute.**

#### 2. Step Functions Metrics (automatic)

| Metric | Namespace | Meaning |
|---|---|---|
| `ExecutionsStarted` | `AWS/States` | How many executions started |
| `ExecutionsSucceeded` | `AWS/States` | How many completed successfully |
| `ExecutionsFailed` | `AWS/States` | How many failed with an error |
| `ExecutionsTimedOut` | `AWS/States` | How many exceeded timeout |
| `ExecutionTime` | `AWS/States` | Average execution duration |
| `ExecutionsAborted` | `AWS/States` | How many were forcibly stopped |

**Granularity by Fail state:** via `ExecutionsFailed` you can filter by Fail state name — e.g., `CART_VALIDATION_FAILED` separately from `PAYMENT_SESSION_FAILED`.

#### 3. API Gateway Metrics (automatic)

| Metric | Namespace | Meaning |
|---|---|---|
| `Count` | `AWS/ApiGateway` | Total request count |
| `4XXError` | `AWS/ApiGateway` | Client errors (400, 401, 404) |
| `5XXError` | `AWS/ApiGateway` | Server errors (500, 502, 503) |
| `Latency` | `AWS/ApiGateway` | Time from receiving request to sending response |
| `IntegrationLatency` | `AWS/ApiGateway` | Time from sending to Lambda to receiving response |

**Key insight:** `Latency − IntegrationLatency` > 100ms → problem on the API Gateway side (e.g., authorizer hanging).

#### 4. Custom Metrics (code)

| Metric | Type | Where Logged |
|---|---|---|
| `payment.created` | Count | `create_payment_session` (PayPal order created successfully) |
| `payment.captured` | Count | `verify_payment` (capture successful) |
| `payment.verified` | Count | `verify_payment` (amount/currency/status match) |
| `payment.failed` | Count | `mark_payment_result` (verified=false) |
| `event.published` | Count | `publish_order_event` (EventBridge put_events success) |
| `db.query.duration` | Histogram | Every repository call (SELECT, INSERT, UPDATE) |
| `paypal.api.duration` | Histogram | Every HTTP call to PayPal REST API |

These metrics are emitted via `boto3.client("cloudwatch").put_metric_data` through a shared `CloudWatchMetrics` helper used by all modules.

#### 5. Business Metrics

| Metric | What It Measures | Business Meaning |
|---|---|---|
| `orders.created` | Orders created per hour | Platform revenue |
| `orders.completed` | Orders paid successfully | Cart→payment conversion |
| `orders.cancelled` | Orders cancelled | Drop-off rate |
| `payment.conversion_rate` | `completed / created` | Payment flow effectiveness |
| `cart.validation_failure_rate` | `CART_VALIDATION_FAILED / total` | Client data quality (or Menu Service bugs) |

---

### 🚨 Alarms

Alarms are configured via **CloudWatch Alarms** — each metric above a threshold triggers an SNS notification (email, Slack, PagerDuty).

| # | Alarm | Metric | Threshold | Period | Action |
|---|---|---|---|---|---|
| 1 | **Lambda Errors** | `Errors >= 3` | 3 errors in 5 min | 5 min | SNS → Slack #alerts + PagerDuty |
| 2 | **Lambda High Latency** | `Duration p95 > 3000ms` | 95th percentile > 3s | 5 min | SNS → Slack #alerts |
| 3 | **Lambda Throttles** | `Throttles >= 1` | Any throttling | 1 min | SNS → Slack #alerts + PagerDuty (critical!) |
| 4 | **SM Execution Failures** | `ExecutionsFailed >= 1` | Any failed execution | 5 min | SNS → Slack #alerts |
| 5 | **SM Cart Validation Spike** | `ExecutionsFailed (CartInvalidFail) >= 5` | 5+ validation failures | 15 min | SNS → Slack #alerts (possible Menu Service down) |
| 6 | **SM Payment Failure Spike** | `ExecutionsFailed (PaymentFailed) >= 3` | 3+ payment failures | 15 min | SNS → Slack + PagerDuty (PayPal issue?) |
| 7 | **API 5XX Spike** | `5XXError >= 5` | 5+ server errors | 5 min | SNS → Slack #alerts + PagerDuty |
| 8 | **API 4XX Spike** | `4XXError >= 20` | 20+ client errors | 15 min | SNS → Slack #alerts (bots? attack?) |
| 9 | **Payment Conversion Drop** | `payment.conversion_rate < 0.7` | Conversion < 70% | 1 hour | SNS → Slack #business |
| 10 | **Cost Anomaly** | `EstimatedCharges > $500/month` | Budget exceeded | 1 day | SNS → Slack #finance + PagerDuty |

#### Escalation Priorities

```
P1 (Critical) — PagerDuty + Slack #alerts:  Lambda Throttles, Payment Failure Spike, API 5XX Spike
P2 (Warning)  — Slack #alerts:               Lambda Errors, Lambda High Latency, SM Failures
P3 (Info)     — Slack #business:              Conversion Drop, Cost Anomaly, Cart Validation Spike
```

#### Composite Alarm: «Service Down»

Combines three conditions via `AND`:
1. `Errors >= 3` (any Lambda)
2. `5XXError >= 3` (API Gateway)
3. `ExecutionsFailed >= 1` (any Step Function)

All three simultaneously = **service is definitively down**. Top-priority PagerDuty alert.

---

### 📊 Dashboards

Three **custom CloudWatch Dashboards** are configured:

#### Dashboard 1: «Order Service — Health»

```
┌──────────────────────────────────────────────────────────┐
│  🟢/🔴 Health Overview (last 3 hours)                     │
│                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │  Lambda      │  │  API GW     │  │  Step Func   │      │
│  │  Errors: 0   │  │  5XX: 0     │  │  Failed: 0   │      │
│  │  Throttles:0 │  │  4XX: 2     │  │  Timeout: 0  │      │
│  │  p95: 1.2s  │  │  p95: 800ms │  │  p95: 4.5s  │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
│                                                          │
│  📈 Lambda Invocations (line chart, per function)         │
│  📈 Lambda Errors (stacked bar, per function)             │
│  📈 Lambda Duration p50/p95/p99 (line chart)              │
│  📈 API Gateway Requests (line chart, 2XX/4XX/5XX)        │
│  📈 SM Executions (line chart, Started/Succeeded/Failed)  │
└──────────────────────────────────────────────────────────┘
```

#### Dashboard 2: «Order Service — Payments»

```
┌──────────────────────────────────────────────────────────┐
│  💳 Payment Flow (last 24 hours)                          │
│                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │  Sessions   │  │  Captured   │  │  Failed     │      │
│  │  Created:42 │  │  OK: 38     │  │  4           │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
│                                                          │
│  📈 Payment Sessions Created (bar chart, per hour)        │
│  📈 Payment Captures (bar chart, per hour)                 │
│  📈 Payment Failures (bar chart, per hour, stacked by     │
│     reason: amount_mismatch / currency_mismatch /         │
│     verification_failed / paypal_error)                   │
│  📈 PayPal API Latency p50/p95/p99 (line chart)           │
│  📈 Payment Conversion Rate (single value, 24h rolling)   │
│  📊 EventBridge Events Published (count per event type)   │
└──────────────────────────────────────────────────────────┘
```

#### Dashboard 3: «Order Service — Cost»

```
┌──────────────────────────────────────────────────────────┐
│  💰 Cost Overview (current month)                         │
│                                                          │
│  ┌────────────────────────────┐                          │
│  │  Total MTD: $127.42        │                          │
│  │  Lambda:       $45.10      │                          │
│  │  Step Func:    $32.80      │                          │
│  │  API Gateway:  $18.90      │                          │
│  │  CloudWatch:   $8.67       │                          │
│  │  Secrets Mgr:  $8.00       │                          │
│  │  Other:        $13.95      │                          │
│  └────────────────────────────┘                          │
│                                                          │
│  📈 Daily Cost (bar chart, stacked by service)            │
│  📈 Lambda Invocations vs Cost (dual-axis line chart)     │
│  📈 Lambda GB-Seconds (line chart)                        │
│  📈 Step Functions State Transitions (line chart)         │
│  📈 Forecast: projected month-end (horizontal threshold)  │
└──────────────────────────────────────────────────────────┘
```

---

### 🔍 Finding Root Cause

When an alarm fires, the investigation order:

```
1. Open Health Dashboard → see what's red
            ↓
2. CloudWatch Logs Insights → search by correlation_id

   fields @timestamp, @message, @logStream
   | filter correlation_id = "abc-123-def"
   | sort @timestamp asc
   | limit 50
            ↓
3. X-Ray Trace Map (if enabled) → see exactly where it failed
            ↓
4. Step Functions Execution History → see which step failed,
   with what error, how long it took
            ↓
5. Fix → deploy via CI/CD (~3 minutes)
```

#### Structured Logging

Every Lambda writes logs in the format:

```json
{
  "timestamp": "2026-07-30T12:34:56.789Z",
  "level": "ERROR",
  "logger": "lambdas.verify_payment.handler",
  "correlation_id": "order-abc123",
  "execution_id": "arn:aws:states:...:execution:xyz",
  "message": "PayPal capture failed for order 5O190127TN364715T",
  "error": "PayPalError: ORDER_NOT_APPROVED",
  "duration_ms": 1240,
  "paypal_order_id": "5O190127TN364715T"
}
```

Key field — **`correlation_id`**: a trace identifier carried from API Gateway → Lambda → Step Functions → all subsequent steps. With it you can find every log for a single order in under a second.

---

# 🌍 DISASTER RECOVERY / התאוששות מאסון / DISASTER RECOVERY

> **RPO, RTO, бэкапы и восстановление после полного отказа региона AWS.**

---

## 9. DR Strategy Overview / אסטרטגיית DR

```mermaid
flowchart LR
    classDef active fill:#27AE60,stroke:#1E8449,color:#fff
    classDef standby fill:#F39C12,stroke:#B7950B,color:#000
    classDef recover fill:#2E86C1,stroke:#1A5276,color:#fff
    classDef external fill:#8E44AD,stroke:#6C3483,color:#fff

    subgraph "🌍 REGION A: eu-west-1 (PRIMARY)"
        direction TB
        RA_Lambda[⚡ 11 Lambdas]:::active
        RA_SF[📋 2 State Machines]:::active
        RA_API[🚪 API Gateway]:::active
        RA_DB[🗄️ Postgres<br/>Primary]:::active
        RA_SM[🔐 Secrets Manager]:::active
        RA_EB[📨 EventBridge]:::active
        RA_Backup[💾 Daily Snapshots<br/>+ PITR logs]:::active
    end

    subgraph "🌍 REGION B: eu-central-1 (STANDBY)"
        direction TB
        RB_DB[🗄️ Postgres<br/>Read Replica]:::standby
        RB_CF[☁️ CloudFormation<br/>/ Terraform template<br/>ready for deploy]:::standby
        RB_SM[🔐 Secrets Manager<br/>replicated creds]:::standby
    end

    subgraph "🌐 EXTERNAL (always available)"
        GH[🐙 GitHub<br/>source of truth]:::external
        PP[🅿️ PayPal<br/>multi-region]:::external
    end

    RA_DB -->|streaming replication| RB_DB
    RA_Backup -->|cross-region copy| RB_DB
    RA_SM -.->|manual replication| RB_SM
    GH -->|CI/CD can deploy<br/>to any region| RB_CF
```

---

## 🇷🇺 Русский — Disaster Recovery

### RPO и RTO — целевые показатели

| Показатель | Значение | Обоснование |
|---|---|---|
| **RPO** (Recovery Point Objective) | **< 5 минут** | Postgres streaming replication + ежедневные снепшоты + PITR (Point-In-Time Recovery) с гранулярностью до 1 секунды |
| **RTO** (Recovery Time Objective) | **< 15 минут** | CI/CD разворачивает весь serverless-стек в standby-регионе за ~3 минуты + время на промоушн read-реплики до primary (~2 мин) + smoke-тесты (~5 мин) + переключение DNS (~5 мин) |

> **Почему такие цифры:** Serverless-архитектура (Lambda + Step Functions + API Gateway) не имеет состояния — «инфраструктура» это просто конфигурация в GitHub. Развернуть её в новом регионе можно одной командой. Единственное stateful-звено — база данных, и её восстановление определяет RPO/RTO.

---

### Стратегия бэкапов

#### 1. База данных (Postgres / Supabase) — **самое важное**

| Уровень | Механизм | Частота | Хранение |
|---|---|---|---|
| **Streaming Replication** | Физическая репликация WAL в standby-регион | Непрерывно (latency < 1s) | Read Replica в `eu-central-1` |
| **Automated Snapshots** | pg_dump / Supabase Scheduled Backups | Каждые 24 часа | S3 (cross-region: eu-west-1 → eu-central-1) |
| **PITR (Point-in-Time Recovery)** | WAL-логи архивируются в S3 | Непрерывно (каждый WAL-сегмент, ~16 MB) | S3 (cross-region), хранение 7 дней |
| **Manual Snapshot** | Перед каждым крупным деплоем/миграцией | По требованию | S3 (cross-region) |

**Проверка бэкапов:** автоматический скрипт раз в неделю поднимает копию БД из последнего снепшота в staging-окружении, прогоняет SQL-дым-тесты и алертит при расхождении.

#### 2. Инфраструктура как код (IaC)

| Артефакт | Где хранится | Как восстанавливается |
|---|---|---|
| **Lambda-код** | GitHub (`src/lambdas/`) | CI/CD → `package_lambdas.py` → deploy в любой регион |
| **ASL State Machines** | GitHub (`orchestration/*.asl.json`) | CI/CD → `aws stepfunctions create-state-machine` |
| **Secrets Manager** | AWS Secrets Manager (primary регион) | Вручную скопирован в standby-регион; ARN обновляется через CI/CD переменные |
| **CI/CD Workflow** | GitHub (`.github/workflows/`) | Не требует восстановления — GitHub сам по себе мульти-регионный |

#### 3. Конфигурация

| Артефакт | Бэкап |
|---|---|
| **AWS_REGION** | GitHub Secrets → может быть переопределён при деплое в другой регион |
| **EVENT_BUS_NAME** | Создаётся заново при деплое (EventBridge — региональный сервис) |
| **PAYMENT_CONFIRMATION_SM_ARN** | Автоматически обновляется при деплое SM в новом регионе |
| **SERVICE_SECRET_ARN** | Должен указывать на секрет в ТЕКУЩЕМ регионе |

---

### Сценарий: полный отказ региона AWS

> **Что происходит, когда `eu-west-1` становится недоступен.**

```mermaid
sequenceDiagram
    participant Ops as 👨‍💻 Ops Engineer
    participant GH as 🐙 GitHub Actions
    participant RB as 🌍 Region B (eu-central-1)
    participant DB as 🗄️ Postgres Standby
    participant PP as 🅿️ PayPal
    participant DNS as 🌐 Route 53 / DNS
    participant Client as 🧑 Client

    Note over Ops,DNS: ⏰ T+0: CloudWatch Composite Alarm «Service Down» сработал

    Ops->>Ops: 1. Подтвердить: это регион, а не баг (AWS Health Dashboard)
    Ops->>DB: 2. Промоутнуть Read Replica до Primary<br/>(SELECT pg_promote() / Supabase UI click)
    DB-->>Ops: ✅ Replica promoted, read/write ready

    Ops->>GH: 3. Запустить deploy workflow<br/>с AWS_REGION=eu-central-1
    GH->>RB: 4. Deploy 11 Lambdas + Layer
    GH->>RB: 5. Deploy 2 State Machines
    GH->>RB: 6. Wire API Gateway + CORS
    GH->>RB: 7. Update Secrets Manager ARN
    GH-->>Ops: ✅ Deploy complete (~3 min)

    Ops->>RB: 8. Smoke tests (curl /health + test order)
    RB-->>Ops: ✅ All green

    Ops->>DNS: 9. Switch Route 53 weighted routing<br/>eu-west-1 weight=0, eu-central-1 weight=100
    DNS-->>Client: api.example.com → eu-central-1

    Client->>RB: POST /api/v1/orders
    RB->>DB: INSERT orders (new primary)
    RB->>PP: PayPal create_order
    PP-->>RB: approval_url
    RB-->>Client: 202 Accepted ✅

    Note over Ops,DNS: ⏰ T+12 min: Service fully operational
```

#### Пошаговый runbook

| Шаг | Действие | Ответственный | Ожидаемое время |
|---|---|---|---|
| 1 | **Обнаружение:** Composite Alarm «Service Down» → PagerDuty | On-call engineer | T+0 |
| 2 | **Диагностика:** AWS Health Dashboard → подтвердить отказ региона | On-call engineer | T+1 min |
| 3 | **Promote DB:** Промоутнуть Read Replica в eu-central-1 до Primary | On-call engineer | T+3 min |
| 4 | **Deploy:** Запустить GitHub Actions workflow с `AWS_REGION=eu-central-1` | CI/CD (автоматически) | T+6 min |
| 5 | **Verify Smoke:** `curl` health-check + создать тестовый заказ | On-call engineer | T+10 min |
| 6 | **DNS Cutover:** Route 53 weighted routing → 100% eu-central-1 | On-call engineer | T+12 min |
| 7 | **Monitor:** Health Dashboard — убедиться что метрики зелёные | On-call engineer | T+15 min |
| 8 | **Post-mortem:** Задокументировать причину, обновить runbook | Team | T+24h |

---

### Что НЕ восстанавливается автоматически (и почему)

| Компонент | Почему не автоматически | Ручной шаг |
|---|---|---|
| **Secrets Manager (standby)** | Секреты реплицируются вручную из соображений безопасности (нет автоматической кросс-регионной репликации секретов в AWS) | Скопировать secret value в `eu-central-1`, обновить `SERVICE_SECRET_ARN` в GitHub Secrets |
| **DNS (Route 53)** | Требует явного решения: уверены ли мы что это отказ региона, а не частичная деградация? | Изменить weighted routing в AWS Console или через CLI |
| **EventBridge Bus** | EventBridge — региональный сервис; downstream-сервисы должны быть готовы принимать события из нового региона | Event bus создаётся при деплое; downstream-сервисы должны подписаться на новый bus |
| **PayPal Webhook URL** | PayPal отправляет webhook на зарегистрированный URL (привязан к региону) | Обновить webhook URL в PayPal Developer Dashboard на новый API Gateway URL |

---

### Тестирование DR

| Тип теста | Частота | Описание |
|---|---|---|
| **Backup Restore Drill** | Раз в неделю (автоматически) | Поднять копию БД из снепшота в staging, прогнать тесты |
| **Region Failover Drill** | Раз в квартал (вручную) | Полный цикл: остановка primary, промоушн standby, деплой, smoke-тесты |
| **Chaos Engineering** | Раз в месяц (вручную) | Случайное отключение одного компонента (DB, Lambda, SM) — проверка Fault Tolerance |

---

## 🇮🇱 עברית — Disaster Recovery

### RPO ו-RTO — מדדי יעד

| מדד | ערך | נימוק |
|---|---|---|
| **RPO** (Recovery Point Objective) | **< 5 דקות** | שכפול Postgres streaming + צילומי מצב יומיים + PITR ברזולוציה של שנייה אחת |
| **RTO** (Recovery Time Objective) | **< 15 דקות** | CI/CD פורס את כל ה-serverless stack לאזור standby תוך ~3 דקות + קידום read replica ל-primary (~2 דקות) + בדיקות smoke (~5 דקות) + החלפת DNS (~5 דקות) |

---

### אסטרטגיית גיבויים

#### 1. בסיס נתונים (Postgres / Supabase)

| רמה | מנגנון | תדירות | אחסון |
|---|---|---|---|
| **Streaming Replication** | שכפול WAL פיזי לאזור standby | רציף (latency < 1s) | Read Replica ב-`eu-central-1` |
| **Automated Snapshots** | pg_dump / Supabase Scheduled Backups | כל 24 שעות | S3 (cross-region) |
| **PITR** | ארכוב WAL ל-S3 | רציף (כל סגמנט WAL, ~16 MB) | S3 (cross-region), שמירה 7 ימים |
| **Manual Snapshot** | לפני כל פריסה גדולה / מיגרציה | לפי דרישה | S3 (cross-region) |

#### 2. תשתית כקוד (IaC)

| ארטיפקט | איפה מאוחסן | איך משחזרים |
|---|---|---|
| **קוד Lambda** | GitHub (`src/lambdas/`) | CI/CD → `package_lambdas.py` → deploy לכל אזור |
| **ASL State Machines** | GitHub (`orchestration/*.asl.json`) | CI/CD → `aws stepfunctions create-state-machine` |
| **Secrets Manager** | AWS Secrets Manager (אזור primary) | מועתק ידנית לאזור standby |
| **CI/CD Workflow** | GitHub (`.github/workflows/`) | לא דורש שחזור — GitHub רב-אזורי בעצמו |

---

### תרחיש: כשל מלא של אזור AWS

| שלב | פעולה | אחראי | זמן משוער |
|---|---|---|---|
| 1 | **גילוי:** Composite Alarm «Service Down» → PagerDuty | מהנדס כונן | T+0 |
| 2 | **דיאגנוסטיקה:** AWS Health Dashboard → אישור כשל אזור | מהנדס כונן | T+1 min |
| 3 | **קידום DB:** קידום Read Replica ב-eu-central-1 ל-Primary | מהנדס כונן | T+3 min |
| 4 | **פריסה:** הרצת GitHub Actions workflow עם `AWS_REGION=eu-central-1` | CI/CD (אוטומטי) | T+6 min |
| 5 | **אימות Smoke:** `curl` health-check + יצירת הזמנת בדיקה | מהנדס כונן | T+10 min |
| 6 | **החלפת DNS:** Route 53 weighted routing → 100% eu-central-1 | מהנדס כונן | T+12 min |
| 7 | **ניטור:** Health Dashboard — וידוא שכל המטריקות ירוקות | מהנדס כונן | T+15 min |
| 8 | **תחקיר:** תיעוד הסיבה, עדכון runbook | צוות | T+24h |

---

### מה לא משוחזר אוטומטית

| רכיב | למה לא אוטומטי | צעד ידני |
|---|---|---|
| **Secrets Manager (standby)** | סודות מועתקים ידנית מטעמי אבטחה | העתקת secret value ל-`eu-central-1`, עדכון `SERVICE_SECRET_ARN` |
| **DNS (Route 53)** | דורש החלטה מפורשת: האם זה באמת כשל אזור? | שינוי weighted routing ב-AWS Console |
| **EventBridge Bus** | שירות אזורי; שירותי downstream צריכים להיות מוכנים | Event bus נוצר בפריסה; downstream צריכים להירשם מחדש |
| **PayPal Webhook URL** | PayPal שולח webhook לכתובת רשומה (קשורה לאזור) | עדכון webhook URL ב-PayPal Developer Dashboard |

---

### בדיקות DR

| סוג בדיקה | תדירות | תיאור |
|---|---|---|
| **Backup Restore Drill** | פעם בשבוע (אוטומטי) | העלאת עותק DB מצילום מצב ב-staging, הרצת בדיקות |
| **Region Failover Drill** | פעם ברבעון (ידני) | מחזור מלא: עצירת primary, קידום standby, פריסה, בדיקות smoke |
| **Chaos Engineering** | פעם בחודש (ידני) | ניתוק אקראי של רכיב אחד (DB, Lambda, SM) — בדיקת עמידות לתקלות |

---

## 🇬🇧 English — Disaster Recovery

### RPO & RTO Targets

| Metric | Target | Rationale |
|---|---|---|
| **RPO** (Recovery Point Objective) | **< 5 minutes** | Postgres streaming replication + daily snapshots + PITR with 1-second granularity |
| **RTO** (Recovery Time Objective) | **< 15 minutes** | CI/CD deploys the entire serverless stack to standby region in ~3 min + read replica promotion (~2 min) + smoke tests (~5 min) + DNS cutover (~5 min) |

> **Why these numbers:** Serverless architecture (Lambda + Step Functions + API Gateway) is stateless — "infrastructure" is just configuration in GitHub. It can be deployed to any region with a single command. The only stateful component is the database, and its recovery determines RPO/RTO.

---

### Backup Strategy

#### 1. Database (Postgres / Supabase) — **most critical**

| Tier | Mechanism | Frequency | Storage |
|---|---|---|---|
| **Streaming Replication** | Physical WAL replication to standby region | Continuous (latency < 1s) | Read Replica in `eu-central-1` |
| **Automated Snapshots** | pg_dump / Supabase Scheduled Backups | Every 24 hours | S3 (cross-region: eu-west-1 → eu-central-1) |
| **PITR (Point-in-Time Recovery)** | WAL logs archived to S3 | Continuous (every WAL segment, ~16 MB) | S3 (cross-region), 7-day retention |
| **Manual Snapshot** | Before every major deploy/migration | On demand | S3 (cross-region) |

**Backup verification:** an automated script weekly restores the latest snapshot to a staging environment, runs SQL smoke tests, and alerts on discrepancies.

#### 2. Infrastructure as Code (IaC)

| Artifact | Stored In | Recovery Method |
|---|---|---|
| **Lambda code** | GitHub (`src/lambdas/`) | CI/CD → `package_lambdas.py` → deploy to any region |
| **ASL State Machines** | GitHub (`orchestration/*.asl.json`) | CI/CD → `aws stepfunctions create-state-machine` |
| **Secrets Manager** | AWS Secrets Manager (primary region) | Manually copied to standby region; ARN updated via CI/CD vars |
| **CI/CD Workflow** | GitHub (`.github/workflows/`) | No recovery needed — GitHub is inherently multi-region |

#### 3. Configuration

| Artifact | Backup |
|---|---|
| **AWS_REGION** | GitHub Secrets — can be overridden when deploying to another region |
| **EVENT_BUS_NAME** | Created fresh on deploy (EventBridge is regional) |
| **PAYMENT_CONFIRMATION_SM_ARN** | Auto-updated when SM is deployed in new region |
| **SERVICE_SECRET_ARN** | Must point to a secret in the CURRENT region |

---

### Scenario: Complete AWS Region Failure

> **What happens when `eu-west-1` becomes unavailable.**

#### Step-by-Step Runbook

| Step | Action | Owner | Target Time |
|---|---|---|---|
| 1 | **Detect:** Composite Alarm «Service Down» → PagerDuty | On-call engineer | T+0 |
| 2 | **Diagnose:** AWS Health Dashboard → confirm region outage | On-call engineer | T+1 min |
| 3 | **Promote DB:** Promote Read Replica in eu-central-1 to Primary | On-call engineer | T+3 min |
| 4 | **Deploy:** Run GitHub Actions workflow with `AWS_REGION=eu-central-1` | CI/CD (automated) | T+6 min |
| 5 | **Verify Smoke:** `curl` health-check + create test order | On-call engineer | T+10 min |
| 6 | **DNS Cutover:** Route 53 weighted routing → 100% eu-central-1 | On-call engineer | T+12 min |
| 7 | **Monitor:** Health Dashboard — confirm all metrics green | On-call engineer | T+15 min |
| 8 | **Post-mortem:** Document root cause, update runbook | Team | T+24h |

---

### What Does NOT Recover Automatically (and Why)

| Component | Why Not Automatic | Manual Step |
|---|---|---|
| **Secrets Manager (standby)** | Secrets are manually replicated for security (no automatic cross-region secret replication in AWS) | Copy secret value to `eu-central-1`, update `SERVICE_SECRET_ARN` in GitHub Secrets |
| **DNS (Route 53)** | Requires explicit decision: is this truly a region outage vs partial degradation? | Change weighted routing in AWS Console or CLI |
| **EventBridge Bus** | EventBridge is regional; downstream services must be ready to consume from new region | Event bus created on deploy; downstream services must subscribe to new bus |
| **PayPal Webhook URL** | PayPal sends webhooks to a registered URL (region-specific) | Update webhook URL in PayPal Developer Dashboard to new API Gateway URL |

---

### DR Testing

| Test Type | Frequency | Description |
|---|---|---|
| **Backup Restore Drill** | Weekly (automated) | Restore DB from latest snapshot to staging, run tests |
| **Region Failover Drill** | Quarterly (manual) | Full cycle: stop primary, promote standby, deploy, smoke tests |
| **Chaos Engineering** | Monthly (manual) | Random component kill (DB, Lambda, SM) — validate Fault Tolerance |

---

## Сводная таблица DR / טבלת סיכום DR / DR Summary

| Аспект | Значение |
|---|---|
| **RPO** | < 5 минут (данные могут быть потеряны не более чем за 5 минут до аварии) |
| **RTO** | < 15 минут (сервис полностью восстановлен через 15 минут после объявления аварии) |
| **Primary Region** | `eu-west-1` (Ireland) |
| **Standby Region** | `eu-central-1` (Frankfurt) |
| **DB Replication** | Streaming (WAL), latency < 1 секунда |
| **DB Backups** | Ежедневные снепшоты + PITR (7 дней хранения) |
| **IaC Recovery** | GitHub → CI/CD → deploy в standby-регион (~3 минуты) |
| **DNS Failover** | Route 53 weighted routing (ручной триггер) |
| **Secrets** | Ручная репликация Secrets Manager между регионами |
| **PayPal Webhook** | Требует обновления URL в PayPal Developer Dashboard |
| **DR Test Frequency** | Еженедельно (backup restore), ежеквартально (full failover) |

---

# 📚 ПОЛНАЯ ВЕРСИЯ / גרסה מלאה / FULL VERSION

---

## 🇷🇺 Русский — Полная версия

### 1. Контекст проекта

**Food Delivery Platform** — это микросервисная экосистема доставки еды. Order Service — один из ключевых сервисов, отвечающий за **жизненный цикл заказа** от создания до оплаты и передачи в доставку.

Остальные сервисы платформы:
- **Menu Service** — меню ресторанов и цены
- **Payment Service** — платёжный шлюз (в нашем случае интегрирован напрямую через PayPal)
- **Delivery Service** — логистика курьеров
- **User Service** — профили клиентов (JWT-авторизация)

### 2. Технологический стек

| Слой | Технология |
|---|---|
| **Runtime** | Python 3.12 |
| **Compute** | AWS Lambda (11 функций, 256 MB RAM, 30s timeout) |
| **Orchestration** | AWS Step Functions (2 state machines, ASL) |
| **API** | AWS HTTP API Gateway v2 (payload format 2.0) |
| **Database** | Supabase (PostgreSQL 15), SQLAlchemy Core |
| **Payments** | PayPal REST API v2 (orders, capture, webhooks) |
| **Events** | Amazon EventBridge (domain events) |
| **Secrets** | AWS Secrets Manager (JSON secret, one-call-per-warm-Lambda cache) |
| **CI/CD** | GitHub Actions + OIDC → AWS |
| **Dependencies** | Pydantic v2, SQLAlchemy, psycopg2, httpx, boto3 |
| **Code Quality** | ruff (format + lint) |

### 3. Архитектурные решения

#### 3.1 Почему Serverless (Lambda + Step Functions)?

- **Масштабирование «из коробки»**: от 0 до тысяч параллельных заказов без ручного скейлинга
- **Оплата за использование**: нет заказов — нет затрат
- **Step Functions** дают built-in retry, error handling, визуализацию состояния каждого заказа
- **Разделение зон ответственности**: каждая Lambda делает ровно одну вещь

#### 3.2 Почему 2 state machine?

**SM#1 — Order Creation (`order-creation-state-machine.asl.json`):**
```
ValidateCart → CartValidChoice → ResolveAddress → CreateOrderStep → CreatePaymentSession
```
5 шагов. Синхронный флоу, запускается из API Gateway. Возвращает клиенту `approval_url` для PayPal.

**SM#2 — Payment Confirmation (`payment-confirmation-state-machine.asl.json`):**
```
VerifyPayment → MarkPaymentResult → PublishOrderEvent → PaymentResultChoice
```
3 шага. Асинхронный флоу, запускается из PayPal webhook.

**Почему разделение?**
- SM#1 завершается ДО того, как клиент оплатил (возвращает URL)
- SM#2 запускается ПОСЛЕ того, как PayPal прислал webhook
- Разные триггеры (API Gateway vs Webhook), разные права доступа, разная логика error handling

#### 3.3 Модель конфигурации

Принято единое правило: **весь рантайм-конфиг читается через `src/shared/config.py`**.

Приоритет:
1. **Secrets Manager** (database_url, DB_USER/PASS, PAYPAL_CLIENT_ID/SECRET, WEBHOOK_ID)
2. **Environment variables** (EVENT_BUS_NAME, ORDER_CREATION_SM_ARN)

Bootstrap-переменные (`SERVICE_SECRET_ARN`, `AWS_REGION`) — **только из окружения**, потому что они нужны чтобы найти сам секрет.

Результат: хендлеры никогда не вызывают `os.environ` напрямую и никогда не вызывают `get_service_secret()` напрямую. Единая точка отказа — `AppError(500, "CONFIGURATION_ERROR")`.

#### 3.4 Идемпотентность

Идемпотентность встроена на **трёх уровнях**:

| Уровень | Механизм |
|---|---|
| **БД (заказы)** | `ON CONFLICT (id) DO UPDATE` + `NOT EXISTS` guard для history |
| **БД (платежи)** | `idempotency_key = f"paypal:{provider_ref}:{order_id}"` уникальный constraint |
| **PayPal** | `capture_order` обрабатывает `ORDER_ALREADY_CAPTURED` (HTTP 422) как успех |

Смысл: **любой шаг state machine можно перезапустить** — результат будет тот же, дублей не будет.

#### 3.5 Lambda Layer vs бандлинг

Раньше: каждая Lambda содержала **весь набор зависимостей** в zip → 11 × ~55 MB ≈ 600 MB артефактов.

Сейчас (FDS-29): зависимости вынесены в **один Lambda Layer** — `order-service-deps`. Каждая функция содержит только `src/` (~5-10 KB).

Результат:
- **Деплой в 10× быстрее**: layer обновляется редко, functions — мгновенно
- **Экономия места**: 11 × 55 MB → 1 × 55 MB + 11 × 5 KB
- **Единая версия зависимостей**: нет дрифта между функциями

#### 3.6 Безопасность

| Что | Как |
|---|---|
| **Secrets Manager** | Значение секрета достаётся **один раз** при холодном старте Lambda, кэшируется в памяти. Само значение **никогда** не пишется в ENV, логи, CI или git |
| **OIDC** | GitHub Actions не использует `AWS_ACCESS_KEY_ID`. Вместо этого — `aws-actions/configure-aws-credentials` с `role-to-assume` |
| **IAM** | Деплоер: только нужные API. Lambda: только `secretsmanager:GetSecretValue` на конкретный ARN + `logs:*`. Ни одного `*` в Resource без необходимости |
| **JWT** | На чтении заказов — `customerId` из токена, а не из query param (защита от подмены) |
| **CORS** | HTTP API Gateway — AllowOrigins из секрета, не захардкожены |

### 4. CI/CD Pipeline (подробно)

Файл: `.github/workflows/deploy-step-functions.yml`

Триггеры: `push: [main, deploy]` + `workflow_dispatch` (ручной запуск)

**7 шагов:**

| # | Шаг | Что делает |
|---|---|---|
| 1 | **Validate ASL** | `json.load()` на оба ASL-файла → fail fast если битый JSON |
| 2 | **Package** | `scripts/package_lambdas.py` → `build/layer.zip` + 11 × `build/<name>.zip` |
| 3 | **Publish Layer** | `aws lambda publish-layer-version` → `order-service-deps` |
| 4 | **Deploy 11 Lambdas** | Для каждой: `get-function` → `create` или `update`. Потом: `SERVICE_SECRET_ARN` + per-func env + `--layers` |
| 5 | **Wire API Gateway** | HTTP API: CORS (idempotent `update-api`), 3 маршрута: `GET /orders`, `GET /orders/{id}`, `POST /orders` |
| 6 | **Render + Deploy SM#1** | Резолвинг реальных ARN через `jq walk`, замена плейсхолдеров, `create/update` state machine |
| 7 | **Render + Deploy SM#2** | То же для payment-confirmation |

Время полного цикла: **~3 минуты**.

### 5. Мониторинг и observability

> Подробный раздел: [📊 МОНИТОРИНГ](#-мониторинг--ניטור--monitoring) — метрики, алерты, дашборды.

- **CloudWatch Metrics** — 55+ автоматических метрик (Lambda + Step Functions + API Gateway) + кастомные (платежи, БД, PayPal latency)
- **CloudWatch Alarms** — 10 алертов с эскалацией P1/P2/P3, включая композитный «Service Down»
- **CloudWatch Dashboards** — 3 дашборда (Health, Payments, Cost) с real-time визуализацией
- **CloudWatch Logs** — структурированные JSON-логи с `correlation_id` для трассировки заказа
- **CloudWatch Logs Insights** — поиск по correlation_id для root cause analysis
- **Step Functions Executions** — визуальный трейс каждого заказа (все шаги, тайминги, ошибки)
- **EventBridge** — доменные события доступны downstream-сервисам

---

## 🇮🇱 עברית — גרסה מלאה

### 1. הקשר הפרויקט

**Food Delivery Platform** — מערכת מיקרו-שירותים למשלוחי אוכל. Order Service הוא שירות מפתח שאחראי על **מחזור החיים של ההזמנה** מיצירה ועד תשלום ומעבר למשלוח.

### 2. מחסנית טכנולוגית

| שכבה | טכנולוגיה |
|---|---|
| **Runtime** | Python 3.12 |
| **Compute** | AWS Lambda (11 פונקציות, 256MB RAM, timeout 30s) |
| **Orchestration** | AWS Step Functions (2 state machines, ASL) |
| **API** | AWS HTTP API Gateway v2 (payload format 2.0) |
| **Database** | Supabase (PostgreSQL 15), SQLAlchemy Core |
| **Payments** | PayPal REST API v2 (orders, capture, webhooks) |
| **Events** | Amazon EventBridge |
| **Secrets** | AWS Secrets Manager (JSON secret, cached per warm Lambda) |
| **CI/CD** | GitHub Actions + OIDC → AWS |

### 3. החלטות ארכיטקטוניות

#### 3.1 למה Serverless?

- **Scalability אוטומטי**: מ-0 עד אלפי הזמנות מקביליות
- **תשלום לפי שימוש**: אין הזמנות = אין עלות
- **Step Functions** מספקים retry, error handling וויזואליזציה מובנים
- **הפרדת אחריות**: כל Lambda עושה בדיוק דבר אחד

#### 3.2 למה 2 state machines?

**SM#1 — Order Creation:**
```
ValidateCart → CartValidChoice → ResolveAddress → CreateOrderStep → CreatePaymentSession
```
5 שלבים. פלואו סינכרוני, מופעל מ-API Gateway. מחזיר `approval_url` ללקוח.

**SM#2 — Payment Confirmation:**
```
VerifyPayment → MarkPaymentResult → PublishOrderEvent → PaymentResultChoice
```
3 שלבים. פלואו אסינכרוני, מופעל מ-PayPal webhook.

**למה הפרדה?**
- SM#1 מסתיים **לפני** שהלקוח שילם
- SM#2 מופעל **אחרי** ש-PayPal שלח webhook
- טריגרים שונים, הרשאות שונות, לוגיקת שגיאות שונה

#### 3.3 מודל קונפיגורציה

כלל יחיד: **כל קונפיגורציית runtime נקראת דרך `src/shared/config.py`**.

עדיפות:
1. **Secrets Manager** (database_url, DB_USER/PASS, PAYPAL_CLIENT_ID/SECRET)
2. **משתני סביבה** (EVENT_BUS_NAME, ORDER_CREATION_SM_ARN)

התוצאה: handlers אף פעם לא קוראים ישירות ל-`os.environ` או `get_service_secret()`.

#### 3.4 אידמפוטנטיות

מובנית ב-**3 רמות**:

| רמה | מנגנון |
|---|---|
| **DB (orders)** | `ON CONFLICT (id) DO UPDATE` + `NOT EXISTS` guard |
| **DB (payments)** | `idempotency_key` unique constraint |
| **PayPal** | `capture_order` מטפל ב-`ORDER_ALREADY_CAPTURED` כהצלחה |

משמעות: **כל שלב ב-state machine ניתן להרצה חוזרת** — ללא כפילויות.

#### 3.5 Lambda Layer

בעבר: כל Lambda הכילה **את כל התלויות** ב-zip → 11 × ~55MB ≈ 600MB.

כיום (FDS-29): תלויות ב-**Lambda Layer** אחד — `order-service-deps`. כל פונקציה מכילה רק `src/`.

תוצאה:
- **פריסה מהירה פי 10**
- **חיסכון במקום**: 55MB + 11×5KB במקום 600MB
- **גרסת תלויות אחידה**

#### 3.6 אבטחה

| מה | איך |
|---|---|
| **Secrets Manager** | ערך הסוד נקרא פעם אחת ב-cold start, נשמר בזיכרון. **אף פעם** לא נכתב ב-ENV, לוגים, CI או git |
| **OIDC** | GitHub Actions ללא `AWS_ACCESS_KEY_ID`. במקום — `role-to-assume` |
| **IAM** | Least Privilege: Deployer — רק ה-APIs הנדרשים. Lambda — רק `secretsmanager:GetSecretValue` על ARN ספציפי |
| **JWT** | בקריאת הזמנות — `customerId` מהטוקן, לא מה-query |
| **CORS** | AllowOrigins מהסוד, לא מקודדים קשיח |

---

## 🇬🇧 English — Full Version

### 1. Project Context

**Food Delivery Platform** — a microservice ecosystem for food delivery. Order Service is a key service responsible for the **full order lifecycle** from creation through payment to handoff to delivery.

Sibling services:
- **Menu Service** — restaurant menus and pricing
- **Payment Service** — payment gateway (integrated directly via PayPal here)
- **Delivery Service** — courier logistics
- **User Service** — customer profiles (JWT auth)

### 2. Technology Stack

| Layer | Technology |
|---|---|
| **Runtime** | Python 3.12 |
| **Compute** | AWS Lambda (11 functions, 256MB RAM, 30s timeout) |
| **Orchestration** | AWS Step Functions (2 state machines, ASL) |
| **API** | AWS HTTP API Gateway v2 (payload format 2.0) |
| **Database** | Supabase (PostgreSQL 15), SQLAlchemy Core |
| **Payments** | PayPal REST API v2 (orders, capture, webhooks) |
| **Events** | Amazon EventBridge (domain events) |
| **Secrets** | AWS Secrets Manager (JSON secret, one-call-per-warm-Lambda cache) |
| **CI/CD** | GitHub Actions + OIDC → AWS |
| **Dependencies** | Pydantic v2, SQLAlchemy, psycopg2, httpx, boto3 |
| **Code Quality** | ruff (format + lint) |

### 3. Architecture Decisions

#### 3.1 Why Serverless (Lambda + Step Functions)?

- **Zero-ops scaling**: 0 to thousands of concurrent orders, no manual intervention
- **Pay-per-use**: no orders = zero cost
- **Step Functions** provide built-in retry, error handling, and per-order execution visualization
- **Single-responsibility Lambdas**: each function does exactly one thing

#### 3.2 Why 2 State Machines?

**SM#1 — Order Creation (`order-creation-state-machine.asl.json`):**
```
ValidateCart → CartValidChoice → ResolveAddress → CreateOrderStep → CreatePaymentSession
```
5 steps. Synchronous flow, triggered from API Gateway. Returns `approval_url` to the client.

**SM#2 — Payment Confirmation (`payment-confirmation-state-machine.asl.json`):**
```
VerifyPayment → MarkPaymentResult → PublishOrderEvent → PaymentResultChoice
```
3 steps. Asynchronous flow, triggered from PayPal webhook.

**Why the split?**
- SM#1 completes BEFORE the customer pays (returns the PayPal URL)
- SM#2 starts AFTER PayPal sends the webhook
- Different triggers (API Gateway vs Webhook), different permissions, different error handling

#### 3.3 Configuration Model

One rule: **all runtime configuration is accessed through `src/shared/config.py`**.

Priority:
1. **Secrets Manager** (`database_url`, `DB_USER`/`DB_PASS`, `PAYPAL_CLIENT_ID`/`SECRET`, `WEBHOOK_ID`)
2. **Environment variables** (`EVENT_BUS_NAME`, `ORDER_CREATION_SM_ARN`)

Bootstrap variables (`SERVICE_SECRET_ARN`, `AWS_REGION`) are **environment-only** — they're needed to locate the secret itself.

Result: handlers never call `os.environ` directly and never call `get_service_secret()` directly. Single failure point: `AppError(500, "CONFIGURATION_ERROR")`.

#### 3.4 Idempotency

Built in at **three layers**:

| Layer | Mechanism |
|---|---|
| **DB (orders)** | `ON CONFLICT (id) DO UPDATE` + `NOT EXISTS` guard for history |
| **DB (payments)** | `idempotency_key = f"paypal:{provider_ref}:{order_id}"` unique constraint |
| **PayPal** | `capture_order` treats `ORDER_ALREADY_CAPTURED` (HTTP 422) as success |

Meaning: **any state machine step is safe to retry** — no duplicates.

#### 3.5 Lambda Layer vs Bundling

Before: each Lambda carried **all dependencies** in its zip → 11 × ~55MB ≈ 600MB of artifacts.

Now (FDS-29): dependencies live in a **single Lambda Layer** — `order-service-deps`. Each function carries only `src/` (~5-10 KB).

Result:
- **10× faster deploys**: layer rarely changes, functions deploy instantly
- **Storage savings**: 55MB + 11×5KB instead of 600MB
- **Single dependency version**: no drift between functions

#### 3.6 Security

| Concern | Approach |
|---|---|
| **Secrets Manager** | Secret value fetched **once** on Lambda cold start, cached in memory. The value itself is **never** written to ENV, logs, CI, or git |
| **OIDC** | GitHub Actions uses `role-to-assume` — no `AWS_ACCESS_KEY_ID` needed |
| **IAM** | Least Privilege. Deployer: only required APIs. Lambda: only `secretsmanager:GetSecretValue` on a specific ARN + `logs:*`. Zero `*` in Resource where avoidable |
| **JWT** | On read endpoints: `customerId` from token claims, not query param (prevents impersonation) |
| **CORS** | HTTP API Gateway — AllowOrigins from secret, not hardcoded |

### 4. CI/CD Pipeline (detailed)

File: `.github/workflows/deploy-step-functions.yml`

Triggers: `push: [main, deploy]` + `workflow_dispatch` (manual)

**7 steps:**

| # | Step | What it does |
|---|---|---|
| 1 | **Validate ASL** | `json.load()` both ASL files → fail fast on malformed JSON |
| 2 | **Package** | `scripts/package_lambdas.py` → `build/layer.zip` + 11 × `build/<name>.zip` |
| 3 | **Publish Layer** | `aws lambda publish-layer-version` → `order-service-deps` |
| 4 | **Deploy 11 Lambdas** | Each: `get-function` → `create` or `update`. Then: `SERVICE_SECRET_ARN` + per-func env + `--layers` |
| 5 | **Wire API Gateway** | HTTP API: CORS (idempotent `update-api`), 3 routes: `GET /orders`, `GET /orders/{id}`, `POST /orders` |
| 6 | **Render + Deploy SM#1** | Resolve real ARNs via `jq walk`, replace placeholders, `create/update` state machine |
| 7 | **Render + Deploy SM#2** | Same for payment-confirmation SM |

Full cycle: **~3 minutes**.

### 5. Monitoring & Observability

> Detailed section: [📊 MONITORING](#-мониторинг--ניטור--monitoring) — metrics, alarms, dashboards.

- **CloudWatch Metrics** — 55+ automatic metrics (Lambda + Step Functions + API Gateway) + custom (payments, DB, PayPal latency)
- **CloudWatch Alarms** — 10 alarms with P1/P2/P3 escalation, including composite «Service Down»
- **CloudWatch Dashboards** — 3 dashboards (Health, Payments, Cost) with real-time visualization
- **CloudWatch Logs** — structured JSON logs with `correlation_id` for per-order tracing
- **CloudWatch Logs Insights** — correlation_id-based search for root cause analysis
- **Step Functions Executions** — visual trace per order (all steps, timings, errors)
- **EventBridge** — domain events available to downstream services

---

# 👤 МОЯ РОЛЬ / התפקיד שלי / MY ROLE

## Как Infrastructure Engineer, я:

### 🔧 Спроектировал (Design)
- Полную serverless-архитектуру: выбор Lambda + Step Functions вместо ECS/EC2
- 2 независимых state machine для разделения синхронного и асинхронного флоу
- Модель конфигурации: Secrets Manager → единая точка входа, fallback на ENV для локальной разработки
- Схему БД: 4 таблицы с правильными constraints, уникальные ключи для идемпотентности
- CORS-стратегию: API-level конфиг, а не per-route

### 🏗️ Реализовал (Build)
- **11 production Lambda-функций** (Python 3.12, Pydantic v2, SQLAlchemy Core)
- **2 ASL-определения state machine** (Amazon States Language)
- **CI/CD pipeline** (GitHub Actions, OIDC, 7 шагов деплоя)
- **Lambda Layer** для общих зависимостей
- **Secrets Manager runtime loader** с кэшированием
- **PayPal полный флоу**: create order → buyer approval → webhook → verify → capture → mark paid → publish event

### 🛡️ Обеспечил безопасность (Secure)
- Ни одного пароля/ключа в коде, логах, ENV-переменных или git-истории
- IAM Least Privilege для деплоера и Lambda execution role
- OIDC вместо долгоживущих IAM-ключей
- Валидация всего входящего через Pydantic (никогда не доверяем client input)

### 📊 Обеспечил production-готовность (Production-Ready)
- **Идемпотентность** на всех критических операциях (БД + PayPal)
- **CORS** на уровне API (не забываем новые методы)
- **Автоматический деплой** из main за 3 минуты
- **Логирование** всех критических путей (успех + ошибка)

### 📝 Написал документацию (Document)
- `docs/FLOW-EXPLAINED.md` — объяснение флоу для не-программистов (аналогии из жизни)
- `docs/deployment.md` — least-privilege IAM политики, GitHub secrets, шаги деплоя
- `docs/payment-e2e-runbook.md` — runbook для сквозного тестирования платежей
- `docs/openapi.yaml` — машиночитаемая API-спецификация
- `readme.md` — описание API, архитектуры, локального запуска
- `AGENTS.md` — контекст проекта для AI-агентов

---

# 📋 ШПАРГАЛКА ДЛЯ ЗАЩИТЫ / דף רמאות להגנה / INTERVIEW CHEAT SHEET

## 5 вещей, которые нужно запомнить / 5 דברים שצריך לזכור / 5 Things to Remember

| # | 🇷🇺 Русский | 🇮🇱 עברית | 🇬🇧 English |
|---|---|---|---|
| 1 | **Serverless**: 11 Lambda + 2 Step Functions, платим только за использование | **Serverless**: 11 Lambda + 2 Step Functions, משלמים רק על שימוש | **Serverless**: 11 Lambda + 2 Step Functions, pay only for usage |
| 2 | **Безопасность**: Secrets Manager, пароли никогда не в коде/логах/ENV | **אבטחה**: Secrets Manager, סיסמאות אף פעם לא בקוד/לוגים/ENV | **Security**: Secrets Manager, passwords never in code/logs/ENV |
| 3 | **Идемпотентность**: любой шаг можно перезапустить без дублей | **אידמפוטנטיות**: כל שלב ניתן להרצה חוזרת ללא כפילויות | **Idempotency**: any step safe to retry, no duplicates |
| 4 | **CI/CD**: GitHub Actions + OIDC → деплой за 3 минуты | **CI/CD**: GitHub Actions + OIDC → פריסה תוך 3 דקות | **CI/CD**: GitHub Actions + OIDC → deploy in 3 minutes |
| 5 | **Lambda Layer**: общие deps отдельно от кода, экономия 90% места | **Lambda Layer**: תלויות משותפות בנפרד, חיסכון של 90% במקום | **Lambda Layer**: shared deps separate from code, 90% space savings |

## Часто задаваемые вопросы / שאלות נפוצות / FAQ

### Q: Почему не ECS/EKS? / למה לא ECS/EKS? / Why not ECS/EKS?
**A:** Serverless здесь идеально: спорадическая нагрузка (заказы неравномерны), хотим платить за использование, а не за простаивающие контейнеры. Step Functions дают built-in retry и визуализацию, чего нет в ECS.

### Q: Как обрабатываются ошибки? / איך מטפלים בשגיאות? / How are errors handled?
**A:** Step Functions ловят ошибки через `Catch`-блоки. Каждая Lambda выбрасывает `AppError` с HTTP-статусом и структурированным кодом. State machine маршрутизирует ошибки в Fail-стейты с читаемыми сообщениями.

### Q: Что будет если упадёт БД? / מה קורה אם בסיס הנתונים נופל? / What if the DB goes down?
**A:** SQLAlchemy выбрасывает исключение → Lambda выбрасывает `AppError(500)` → Step Functions автоматически ретраит шаг (настроено в ASL). RDS/Supabase имеет свои механизмы HA.

### Q: Как масштабируется? / איך זה מתרחב? / How does it scale?
**A:** AWS Lambda автоматически масштабируется параллельно до 1000 одновременных выполнений (по умолчанию, можно увеличить). Step Functions — до десятков тысяч параллельных execution. Postgres через Supabase — connection pooler.

---

# 🗺️ КАРТА РЕПОЗИТОРИЯ / מפת הריפוזיטורי / REPO MAP

```
order-service/
├── .github/workflows/
│   ├── deploy-step-functions.yml    ← Главный CI/CD пайплайн
│   └── python-ci.yml                ← ruff lint + format
├── docs/
│   ├── INFRA-ENGINEER-OVERVIEW.md   ← 📍 ВЫ ЗДЕСЬ
│   ├── FLOW-EXPLAINED.md            ← Флоу для не-программистов
│   ├── deployment.md                ← IAM политики, secrets, деплой
│   ├── payment-e2e-runbook.md       ← Runbook тестирования платежей
│   └── openapi.yaml                 ← OpenAPI 3.0 спека
├── orchestration/
│   ├── order-creation-state-machine.asl.json   ← SM#1 (создание заказа)
│   └── payment-confirmation-state-machine.asl.json ← SM#2 (платёж)
├── src/
│   ├── lambdas/          ← 11 Lambda handlers (entry points)
│   ├── modules/          ← Бизнес-логика (orders, payments, menu, events)
│   └── shared/           ← Инфра (config, db, aws, http, errors, utils)
├── tests/                ← Unit-тесты + fixtures
├── scripts/
│   ├── package_lambdas.py ← Упаковка Lambda + Layer
│   └── invoke_local.py   ← Локальный запуск одной Lambda
├── requirements.txt       ← Python deps (dev)
└── requirements-lambda.txt ← Python deps (production, идут в Layer)
```

---

**Создано:** 30 июля 2026  
**Версия:** FDS-42  
**Для:** защиты на позицию Infrastructure / DevOps / Cloud Engineer
