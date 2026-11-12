# 🤖 Multi-Agent Customer Support System

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Django 6.0](https://img.shields.io/badge/django-6.0-092E20.svg?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![LangChain](https://img.shields.io/badge/LangChain-1.3+-1C3C3C.svg?logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Google Gemini](https://img.shields.io/badge/Google%20Gemini-Flash%203.6-4285F4.svg?logo=google&logoColor=white)](https://ai.google.dev/)
[![PostgreSQL 16](https://img.shields.io/badge/PostgreSQL-16-336791.svg?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20Store-FF6F00.svg)](https://www.trychroma.com/)
[![Docker Compose](https://img.shields.io/badge/Docker%20Compose-Enabled-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com/)
[![Bootstrap 5](https://img.shields.io/badge/Bootstrap-5.3-7952B3.svg?logo=bootstrap&logoColor=white)](https://getbootstrap.com/)

[![OctoCounts](https://api.octocounts.com/badge/hima97u/multi-agent-customer-support/branch/main)](https://octocounts.com/github/hima97u/multi-agent-customer-support/tree/main?analysis=%7B%22ignoredDirs%22%3A%5B%5D%2C%22ignoredLanguages%22%3A%5B%5D%2C%22profile%22%3A%22default%22%2C%22includeDocs%22%3Afalse%2C%22includeTests%22%3Afalse%2C%22includeGenerated%22%3Afalse%7D)

An enterprise-grade, autonomous **Multi-Agent Customer Support & Decision Platform** built with **Django**, **LangChain**, and **Google Gemini LLM**. The system features a 3-tier hierarchical agent architecture that autonomously handles customer inquiries, verifies delivery logistics, retrieves policy documentation via Retrieval-Augmented Generation (RAG), and arbitrates high-risk refund requests through automated managerial escalation and fraud risk profiling.

---

## 📖 Table of Contents

- [1. Overview](#1-overview)
- [2. Key Features](#2-key-features)
- [3. Architecture Diagram](#3-architecture-diagram)
- [4. Request Flow Diagrams](#4-request-flow-diagrams)
- [5. Database Schema](#5-database-schema)
- [6. Tech Stack](#6-tech-stack)
- [7. Project Structure](#7-project-structure)
- [8. Setup & Installation](#8-setup--installation)
- [9. Environment Variables](#9-environment-variables)
- [10. API Endpoints](#10-api-endpoints)
- [11. Agents Overview](#11-agents-overview)
- [12. Monitoring Dashboard](#12-monitoring-dashboard)
- [13. Roadmap & Known Limitations](#13-roadmap--known-limitations)
- [14. License & Contributing](#14-license--contributing)

---

## 1. Overview

Modern e-commerce customer support requires balancing rapid, empathetic customer interactions with strict adherence to business policies and fraud prevention. The **Multi-Agent Customer Support System** replaces static scripted bots with a collaborative network of specialized AI agents designed for **Roger Store** (a consumer electronics retail brand). Customers interact with a front-line AI support assistant via an interactive portal tied directly to their live orders.

The platform coordinates three distinct agents: **Sage** (Front-line Tier-1 Support), **Brimstone** (Senior Support Manager), and **Cypher** (Fraud Risk Analyst). Instead of hardcoded if-else routing, the agents use tool calling and nested delegation to review customer order history, consult real-time tracking data, query an embedded vector store for warranty/refund policies, evaluate dispute summaries, and calculate customer fraud risk metrics before rendering decisions.

For operational transparency, the system includes a real-time **Decision-Monitoring Dashboard** for support supervisors. Powered by Server-Sent Events (SSE) and LangChain tool middleware, the dashboard provides a live audit trail that streams every prompt, database lookup, policy retrieval, inter-agent handoff, and final reasoning step as it happens in real time.

---

## 2. Key Features

- **3-Tier Hierarchical Multi-Agent System**:
  - **Sage (Tier 1)**: Front-line customer service, order inquiry resolution, tracking lookups, policy Q&A, and refund request intake.
  - **Brimstone (Tier 2)**: Managerial arbitration for refunds, policy exceptions, and escalation oversight.
  - **Cypher (Tier 3)**: Specialized fraud analytics evaluating 90-day refund frequency and refund-to-order ratios.
- **Agent-as-a-Tool Nested Delegation**: Seamless handoffs where higher-tier agents execute as tools within the lower-tier agent's reasoning loop without breaking customer context.
- **RAG Policy Search (Retrieval-Augmented Generation)**: Vector-backed search across company PDF manuals (`refund_policy.pdf`, `warranty_policy.pdf`, `product_faq.pdf`) stored in **ChromaDB**.
- **Real-Time Live Audit Dashboard**: Staff monitoring view powered by **Server-Sent Events (SSE)** with zero frontend page polling.
- **LangChain Tool Middleware**: Intercepts and logs tool execution arguments and results directly into the PostgreSQL audit log (`AgentLog`).
- **Conversational Memory**: `InMemorySaver` checkpointer maintaining stateful conversation history per customer session.
- **Production-Ready Relational Model**: Complete Django data layer tracking Products, Orders, Refund Requests, Conversations, Messages, and Audit Logs.
- **Synthetic Data Seeding & Testing Suite**: CLI commands and scripts to seed realistic e-commerce transactions, refund patterns, and fraud scenarios.

---

## 3. Architecture Diagram

The system employs a layered architecture separating presentation, web server routing, multi-agent orchestration, data persistence, vector retrieval, and external LLM APIs.

```mermaid
flowchart TD
    subgraph ClientLayer["🖥️ Presentation & Client Layer"]
        CustomerBrowser["Customer Web Interface<br/>(Order Portal & Live Chat Widget)"]
        StaffBrowser["Staff Admin Console<br/>(Decision-Monitoring Live Dashboard)"]
    end

    subgraph DjangoServer["⚙️ Django Web Server (ai_employee_main)"]
        URLRouter["URL Routing Engine<br/>(ai_employee_main/urls.py)"]
        AuthModule["Django Session & Auth<br/>(Staff & User Access Control)"]
        OrdersApp["Orders App (orders)<br/>(orders_list, order_detail)"]
        SupportApp["Support App (support)<br/>(chat, dashboard, stream views)"]
        EventQueue["In-Memory Event Pub/Sub<br/>(support/event_queue.py)"]
    end

    subgraph AgentLayer["🤖 Hierarchical Multi-Agent Layer (support/langchain_agents.py)"]
        SageAgent["🟢 Sage (Tier 1 Support Agent)<br/>create_agent(llm, tools, checkpointer)"]
        BrimstoneAgent["🟡 Brimstone (Tier 2 Manager Agent)<br/>create_agent(llm, [assess_fraud_risk])"]
        CypherAgent["🔴 Cypher (Tier 3 Risk Agent)<br/>create_agent(llm, [get_customer_risk_profile])"]
        Middleware["Tool Execution Middleware<br/>(@wrap_tool_call)"]
    end

    subgraph ToolsLayer["🔧 Tools & Service Layer"]
        LCTools["LangChain Tool Wrappers<br/>(support/langchain_tools.py)"]
        CoreTools["Core Tool Functions<br/>(support/tools.py)"]
        TrackingMock["Carrier Tracking Mock<br/>(support/tracking_data.py)"]
        RAGPipeline["RAG Engine<br/>(support/rag.py)"]
    end

    subgraph DataLayer["🗄️ Persistence & Vector Data"]
        PostgresDB[("PostgreSQL 16 Database<br/>(Users, Orders, Refunds, Conversations, Logs)")]
        ChromaDB[("ChromaDB Vector Store<br/>(Collection: roger_store_docs)")]
    end

    subgraph ExternalServices["☁️ External Services"]
        GeminiAPI["Google Gemini API<br/>(gemini-3.6-flash via LangChain Google GenAI)"]
    end

    %% Client Interactions
    CustomerBrowser -->|"POST /support/chat/{order_id}/ (JSON)"| URLRouter
    StaffBrowser -->|"GET /support/dashboard/ & /stream/{id}/"| URLRouter

    URLRouter --> AuthModule
    URLRouter --> OrdersApp
    URLRouter --> SupportApp

    OrdersApp -->|"Queries Order & Refund History"| PostgresDB
    SupportApp -->|"Initializes Agent Turn"| SageAgent
    SupportApp -->|"Publishes User Events"| EventQueue
    EventQueue -->|"SSE text/event-stream"| StaffBrowser

    %% Agent Interactions
    SageAgent -->|"Invokes LLM with Context & Tools"| GeminiAPI
    SageAgent -->|"Tool Calls intercepted by"| Middleware
    Middleware -->|"Emits tool_call / tool_result events"| EventQueue
    Middleware -->|"Persists Audit Records (AgentLog)"| PostgresDB
    Middleware -->|"Delegates to Tool Wrappers"| LCTools

    LCTools --> CoreTools
    CoreTools -->|"SQL Queries (Orders, Refunds, Risk Stats)"| PostgresDB
    CoreTools -->|"Shipment Status Queries"| TrackingMock
    CoreTools -->|"Document Similarity Search"| RAGPipeline
    RAGPipeline -->|"Vector Query (top_k=3)"| ChromaDB

    %% Multi-Agent Escalation Chain
    SageAgent -->|"escalate_to_manager(case_summary)"| BrimstoneAgent
    BrimstoneAgent -->|"Invokes LLM for Manager Review"| GeminiAPI
    BrimstoneAgent -->|"assess_fraud_risk(user_id)"| CypherAgent
    CypherAgent -->|"Invokes LLM for Risk Profiling"| GeminiAPI
    CypherAgent -->|"Calls get_customer_risk_profile"| CoreTools
    CypherAgent --"Emits Risk Verdict (LOW / MED / HIGH)"--> BrimstoneAgent
    BrimstoneAgent --"Emits Decision (APPROVE / DENY / ESCALATE)"--> SageAgent
    SageAgent -->|"Returns Human-Friendly Final Reply"| SupportApp
    SupportApp -->|"JSON Response {reply}"| CustomerBrowser
```

---

## 4. Request Flow Diagrams

### Flow A: Multi-Agent Refund Escalation & Fraud Risk Analysis
This sequence illustrates the end-to-end execution when a customer requests a refund on an existing order.

```mermaid
sequenceDiagram
    autonumber
    actor Customer as 👤 Customer
    participant View as ⚙️ Django View (support/views.py)
    participant EventQ as ⚡ Event Queue (Pub/Sub)
    participant Sage as 🟢 Sage (Support Agent)
    participant Brimstone as 🟡 Brimstone (Manager Agent)
    participant Cypher as 🔴 Cypher (Risk Agent)
    participant LLM as ☁️ Google Gemini LLM
    participant DB as 🗄️ PostgreSQL
    actor Supervisor as 👁️ Staff Supervisor

    Customer->>View: POST /support/chat/{order_id}/ {"message": "I want a refund for damaged item"}
    View->>DB: Get or Create Conversation & Save user Message
    View->>EventQ: publish("user_message", content)
    EventQ-->>Supervisor: SSE Stream: New Customer Message
    View->>Sage: run_support_agent_langchain(user_message, conv_id, order_id, user_id)

    Sage->>LLM: invoke(messages + tools)
    LLM-->>Sage: tool_call: get_order_details(order_id)
    Sage->>EventQ: publish("tool_call", "get_order_details")
    Sage->>DB: Query Order details & Save AgentLog
    Sage-->>LLM: Tool Result: Order #12, Amount ₹4,499, Delivered

    LLM-->>Sage: tool_call: escalate_to_manager(case_summary)
    Sage->>EventQ: publish("tool_call", "escalate_to_manager")
    Sage->>Brimstone: run_manager_agent_langchain(case_summary, conv_id)
    Brimstone->>EventQ: publish("manager", "Case received for review")
    Brimstone->>DB: Save AgentLog(manager)

    Brimstone->>LLM: invoke(case_summary + manager_tools)
    LLM-->>Brimstone: tool_call: assess_fraud_risk(user_id)
    Brimstone->>EventQ: publish("manager", "Consulting risk agent...")
    Brimstone->>Cypher: run_risk_agent_langchain(user_id, conv_id)
    Cypher->>EventQ: publish("risk", "Starting fraud assessment")

    Cypher->>LLM: invoke(user_id + risk_tools)
    LLM-->>Cypher: tool_call: get_customer_risk_profile(user_id)
    Cypher->>DB: Query Order/Refund stats (Total: 6, Refunds: 1, Ratio: 0.17)
    Cypher-->>LLM: Return risk stats
    LLM-->>Cypher: Verdict: LOW Risk (Legitimate purchase history)
    Cypher->>EventQ: publish("risk", "Verdict: LOW - Proceed with refund")
    Cypher->>DB: Save AgentLog(risk)
    Cypher-->>Brimstone: Return Risk Verdict string

    Brimstone-->>LLM: Feed Risk Verdict
    LLM-->>Brimstone: Decision: APPROVE_REFUND (Policy compliant)
    Brimstone->>EventQ: publish("manager", "Decision: APPROVE_REFUND")
    Brimstone->>DB: Save AgentLog(manager)
    Brimstone-->>Sage: Manager Decision string

    Sage-->>LLM: Feed Manager Decision
    LLM-->>Sage: "I have processed your request and approved the refund for Order #12."
    Sage->>EventQ: publish("final", reply_text)
    Sage->>EventQ: publish("done")
    Sage->>DB: Save AgentLog(final)
    Sage-->>View: final_reply text
    View->>DB: Save agent Message
    View-->>Customer: HTTP 200 OK {"reply": "..."}
```

### Flow B: General Policy Inquiry with RAG Retrieval
This sequence illustrates how Sage resolves general warranty/policy inquiries using ChromaDB vector search.

```mermaid
sequenceDiagram
    autonumber
    actor Customer as 👤 Customer
    participant View as ⚙️ Django View
    participant Sage as 🟢 Sage (Support Agent)
    participant LLM as ☁️ Google Gemini LLM
    participant Tools as 🔧 langchain_tools.py
    participant RAG as 📚 RAG Engine (rag.py)
    participant Chroma as 🗄️ ChromaDB (Vector Store)

    Customer->>View: POST /support/chat/{order_id}/ {"message": "What is the warranty period for headphones?"}
    View->>Sage: run_support_agent_langchain()
    Sage->>LLM: invoke(contextual_message)
    LLM-->>Sage: tool_call: search_knowledge_base("warranty period for headphones")
    Sage->>Tools: search_knowledge_base("warranty period for headphones")
    Tools->>RAG: search_knowledge_base(query)
    RAG->>Chroma: query(query_texts, n_results=3)
    Chroma-->>RAG: Matched chunks from warranty_policy.pdf
    RAG-->>Tools: "All Roger headphones carry a 1-year limited manufacturer warranty..."
    Tools-->>Sage: Tool execution result
    Sage->>LLM: invoke(tool_result)
    LLM-->>Sage: "Our headphones include a 1-year limited manufacturer warranty covering hardware defects."
    Sage-->>View: final_reply
    View-->>Customer: HTTP 200 OK {"reply": "..."}
```

---

## 5. Database Schema

The relational schema is implemented in Django ORM across the `orders` and `support` apps.

```mermaid
erDiagram
    AUTH_USER ||--o{ ORDER : "places (1:N)"
    AUTH_USER ||--o{ REFUND_REQUEST : "submits (1:N)"
    AUTH_USER ||--o{ CONVERSATION : "initiates (1:N)"
    PRODUCT ||--o{ ORDER : "contains (1:N)"
    ORDER ||--o{ REFUND_REQUEST : "has (1:N)"
    ORDER ||--o{ CONVERSATION : "discussed_in (1:N)"
    CONVERSATION ||--o{ MESSAGE : "contains (1:N)"
    CONVERSATION ||--o{ AGENT_LOG : "generates (1:N)"

    AUTH_USER {
        int id PK
        string username "Unique account name"
        string email "User email address"
        string first_name "First name"
        string last_name "Last name"
        boolean is_staff "Grants dashboard access"
        boolean is_superuser "Admin access"
    }

    PRODUCT {
        bigint id PK
        string name "Product title (max 255)"
        text description "Catalog specifications"
        decimal price "Product pricing (10, 2)"
        string category "Product classification"
        boolean in_stock "Inventory status"
    }

    ORDER {
        bigint id PK
        int user_id FK "References auth_user"
        bigint product_id FK "References product (nullable)"
        string product_name "Snapshot of product title"
        decimal amount "Billed order total"
        string status "pending | dispatched | delivered | cancelled"
        string carrier "Logistics partner (e.g., BlueDart)"
        string tracking_number "Airway bill tracking code"
        text delivery "Shipping destination address"
        datetime created_at "Order placement timestamp"
        datetime updated_at "Record last update timestamp"
    }

    REFUND_REQUEST {
        bigint id PK
        bigint order_id FK "References order"
        int user_id FK "References auth_user"
        text reason "Customer dispute rationale"
        string status "pending | approved | denied"
        datetime created_at "Dispute submission timestamp"
    }

    CONVERSATION {
        bigint id PK
        int user_id FK "References auth_user"
        bigint order_id FK "References order"
        datetime created_at "Session initialization time"
    }

    MESSAGE {
        bigint id PK
        bigint conversation_id FK "References conversation"
        string role "user | agent"
        text content "Message body text"
        datetime created_at "Timestamp of message"
    }

    AGENT_LOG {
        bigint id PK
        bigint conversation_id FK "References conversation"
        string event_type "support | tool_call | tool_result | manager | risk | final"
        text message "Audit log description / JSON payload"
        datetime created_at "Event creation timestamp"
    }
```

> 📌 **Non-Relational Vector Storage (ChromaDB)**:
> In addition to PostgreSQL, **ChromaDB** maintains an independent collection named `roger_store_docs`. It stores 500-character vector embeddings of company PDF documents (`refund_policy.pdf`, `warranty_policy.pdf`, `product_faq.pdf`) and ingested database records for fast similarity lookup during RAG operations.

---

## 6. Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Backend Web Framework** | **Django 6.0.7** | Core application server, ORM, URL routing, user authentication, and admin portal. |
| **Admin UI Theme** | **django-jazzmin 3.0.5** | Modern, responsive interface for standard Django administration. |
| **AI & Agent Orchestration** | **LangChain 1.3+ / LangGraph** | Agent creation (`create_agent`), tool calling, conversational memory (`InMemorySaver`), and middleware. |
| **LLM Provider** | **Google Gemini (`gemini-3.6-flash`)** | Foundation language model powering reasoning, tool selection, and text generation. |
| **Vector Store / RAG** | **ChromaDB 1.5.9** | Persistent vector database indexing policy documents with embedding similarity search. |
| **Relational Database** | **PostgreSQL 16 (psycopg 3.3.4)** | Primary ACID store for users, catalog products, orders, refunds, and agent audit trails. |
| **Real-Time Streaming** | **Server-Sent Events (SSE)** | Unidirectional live streaming of agent audit logs to the supervisor dashboard via Python `queue.Queue`. |
| **Containerization** | **Docker & Docker Compose** | Multi-container setup for local PostgreSQL and ChromaDB server instances. |
| **Frontend Presentation** | **Bootstrap 5.3 + Vanilla JS** | Lightweight, clean UI styling for customer order management and split-pane monitoring. |
| **Document Parsing** | **pypdf 6.16.1** | Extracts raw text from company policy PDFs for vector chunking and embedding. |

---

## 7. Project Structure

```
multi-agent-customer-support/
├── .env                                  # Environment variables (API keys, DB credentials)
├── .gitignore                            # Git ignore specifications
├── data.json                             # Seed dump fixture containing demo users and orders
├── docker-compose.yml                    # Docker orchestration for PostgreSQL and ChromaDB
├── manage.py                             # Django CLI management entry point
├── populate_test_data.py                 # Standalone script to populate Roger Store test data
├── requirements.txt                      # Project Python dependencies
│
├── ai_employee_main/                     # Django project configuration package
│   ├── __init__.py
│   ├── asgi.py                           # ASGI entry point for async servers
│   ├── settings.py                       # Project configuration, installed apps, DB settings
│   ├── urls.py                           # Root URL router mapping /orders/, /support/, /admin/
│   └── wsgi.py                           # WSGI entry point for standard servers
│
├── orders/                               # Orders Django application
│   ├── admin.py                          # Model registration in Jazzmin admin
│   ├── apps.py                           # App configuration metadata
│   ├── models.py                         # Product, Order, and RefundRequest models
│   ├── urls.py                           # Order URLs (/orders/, /orders/<id>/)
│   ├── views.py                          # orders_list and order_detail views
│   ├── fixtures/                         # Fixture JSON files for demo & fraud testing
│   │   ├── demo_data.json
│   │   └── fraud_test_data.json
│   ├── graph/                            # Work-in-progress LangGraph state machine scaffold
│   │   ├── nodes.py                      # LangGraph agent execution node wrappers
│   │   ├── routing.py                    # State routing logic (future phase)
│   │   ├── state.py                      # TypedDict definition of SupportState
│   │   └── workflow.py                   # StateGraph compilation (future phase)
│   └── management/
│       └── commands/
│           └── seed_data.py              # Management command: python manage.py seed_data
│
├── support/                              # AI Multi-Agent & RAG application
│   ├── admin.py                          # Registration of Conversation, Message, AgentLog
│   ├── apps.py                           # App configuration metadata
│   ├── agents.py                         # System prompts & raw Google GenAI SDK loops
│   ├── event_queue.py                    # In-memory pub/sub event registry for SSE streaming
│   ├── langchain_agents.py               # Active LangChain multi-agent orchestration runtime
│   ├── langchain_tools.py                # @tool decorated wrappers for LangChain agents
│   ├── models.py                         # Conversation, Message, and AgentLog audit models
│   ├── rag.py                            # ChromaDB PDF loader, chunker, and search pipeline
│   ├── tools.py                          # Core database lookup & risk calculation logic
│   ├── tracking_data.py                  # Mock carrier logistics dataset (BlueDart, Delhivery, etc.)
│   ├── urls.py                           # Support routes (/support/chat/, /support/dashboard/)
│   ├── views.py                          # Chat endpoint, dashboard view, and SSE streaming view
│   └── documents/                        # Knowledge base policy PDFs for RAG indexing
│       ├── product_faq.pdf               # Common product FAQs and specs
│       ├── refund_policy.pdf             # Official refund timelines and conditions
│       └── warranty_policy.pdf           # 1-year warranty coverage documentation
│
└── templates/                            # HTML templates
    ├── login.html                        # User authentication login view
    ├── orders_list.html                  # Customer order list view
    ├── order_detail.html                 # Customer order detail with integrated chat widget
    └── support/                          # Support staff supervisor views
        ├── dashboard_base.html           # Staff dashboard base layout with sidebar
        ├── dashboard.html                # Overview list of customer conversations and statuses
        └── conversation_detail.html      # Split-screen live chat transcript and agent audit stream
```

---

## 8. Setup & Installation

### Prerequisites
- **Python 3.12+**
- **Docker & Docker Compose**
- **Google Gemini API Key** ([Get a key from Google AI Studio](https://aistudio.google.com/))

---

### Step 1: Clone the Repository
```bash
git clone https://github.com/hima97u/multi-agent-customer-support.git
cd multi-agent-customer-support
```

### Step 2: Configure Environment Variables
Create a `.env` file in the project root by copying the template:
```bash
cp .env.example .env
```
Ensure `.env` contains valid credentials (see [Section 9](#9-environment-variables)).

### Step 3: Launch Supporting Infrastructure
Start PostgreSQL and ChromaDB containers:
```bash
docker compose up -d
```
Verify that PostgreSQL (`localhost:5432`) and ChromaDB (`localhost:8001`) are healthy.

### Step 4: Setup Virtual Environment & Install Dependencies
```bash
# Create virtual environment
python -m venv virtualEnv

# Activate environment (Windows PowerShell)
.\virtualEnv\Scripts\Activate.ps1
# Or Windows Command Prompt:
# .\virtualEnv\Scripts\activate.bat
# Or Linux/macOS:
# source virtualEnv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 5: Run Database Migrations
Apply Django migrations to PostgreSQL:
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Ingest Knowledge Base Documents into ChromaDB
Index the policy PDF documents into ChromaDB:
```bash
python -c "from support.rag import load_documents; load_documents()"
```

### Step 7: Populate Demo Data
Populate realistic users, products, orders, and refund scenarios:
```bash
python populate_test_data.py
```
*(Default test account password created by script: `qwerty@123`)*

*Optional: To create a custom superuser for the admin dashboard:*
```bash
python manage.py createsuperuser
```

### Step 8: Start the Django Development Server
```bash
python manage.py runserver 127.0.0.1:8000
```

### Step 9: Access the Platform
- **Customer Portal**: [http://127.0.0.1:8000/orders/](http://127.0.0.1:8000/orders/) *(Login with `rathan`, `priya`, `arjun`, etc. / Password: `qwerty@123`)*
- **Staff Monitoring Dashboard**: [http://127.0.0.1:8000/support/dashboard/](http://127.0.0.1:8000/support/dashboard/) *(Requires staff account)*
- **Django Jazzmin Admin**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## 9. Environment Variables

All sensitive credentials and environment configurations are managed via `.env` using `python-decouple`.

| Variable | Type | Required | Description | Example |
|---|---|---|---|---|
| `SECRET_KEY` | `string` | **Yes** | Django secret key for cryptographic signing | `django-insecure-k3y-eX@mpl3...` |
| `DEBUG` | `boolean` | **Yes** | Enables Django debug mode (`True` for dev, `False` for prod) | `True` |
| `GEMINI_API_KEY` | `string` | **Yes** | Google Gemini API Key | `AIzaSyD...` |
| `MODEL_NAME` | `string` | **Yes** | Gemini model identifier | `gemini-3.6-flash` |
| `POSTGRES_DB` | `string` | **Yes** | PostgreSQL database name | `customer_support` |
| `POSTGRES_USER` | `string` | **Yes** | PostgreSQL database username | `postgres` |
| `POSTGRES_PASSWORD` | `string` | **Yes** | PostgreSQL database password | `postgres` |
| `POSTGRES_HOST` | `string` | No | PostgreSQL host address (defaults to `localhost`) | `localhost` |
| `POSTGRES_PORT` | `integer` | No | PostgreSQL port (defaults to `5432`) | `5432` |
| `CHROMA_HOST` | `string` | No | ChromaDB service host (defaults to `localhost`) | `localhost` |
| `CHROMA_PORT` | `integer` | No | ChromaDB service port (defaults to `8001`) | `8001` |

---

## 10. API Endpoints

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `GET` | `/login/` | Displays customer/staff login form | Public |
| `POST` | `/logout/` | Logs out the current session | Authenticated |
| `GET` | `/orders/` | Lists all past and current orders for the logged-in user | Authenticated |
| `GET` | `/orders/<int:order_id>/` | Order details page with embedded AI customer support chat widget | Authenticated (Order Owner) |
| `POST` | `/support/chat/<int:order_id>/` | Receives customer message, executes agent loop, returns JSON response | Authenticated (Order Owner) |
| `GET` | `/support/dashboard/` | Supervisor dashboard listing all active/past conversations | Staff Only (`is_staff=True`) |
| `GET` | `/support/dashboard/<int:conversation_id>/` | Split-pane conversation detail: transcript + real-time audit log | Staff Only (`is_staff=True`) |
| `GET` | `/support/dashboard/stream/<int:conversation_id>/` | Server-Sent Events (SSE) endpoint streaming real-time agent execution events | Staff / Session Auth |
| `GET` | `/admin/` | Django Jazzmin Admin Portal | Superuser / Staff |

---

## 11. Agents Overview

The agent hierarchy coordinates tasks without losing conversational continuity:

| Agent Name | Role & Tier | Core Responsibility | Input Payload | Output Format | Trigger Condition |
|---|---|---|---|---|---|
| **Sage** | **Tier 1**<br/>Support Specialist | Handles customer greetings, checks order status, inspects delivery tracking, queries RAG knowledge base, collects refund reasons. | Customer message string, conversation context, order ID, user ID. | Conversational customer reply (plain text, conversational, no markdown/emojis). | Always invoked upon customer message submission at `/support/chat/<id>/`. |
| **Brimstone** | **Tier 2**<br/>Support Manager | Evaluates escalated refund requests, policy exceptions, and customer history; arbitrates refund approval/denial. | `case_summary` containing order details, refund history, and customer complaint. | Structured decision: `APPROVE_REFUND`, `DENY_REFUND`, or `ESCALATE_TO_RISK` + justification. | Triggered by Sage calling `escalate_to_manager(case_summary)` when a refund or exception is requested. |
| **Cypher** | **Tier 3**<br/>Fraud Risk Analyst | Analyzes customer order frequency, 90-day refund frequency, and refund-to-order ratio to detect abuse patterns. | Customer `user_id`. | Risk report: `Risk Level: LOW / MEDIUM / HIGH`, Key Signals, and Manager Recommendation. | Triggered by Brimstone calling `assess_fraud_risk(user_id)` when refund circumstances warrant fraud analysis. |

---

## 12. Monitoring Dashboard

The **Decision-Monitoring Dashboard** provides full observability into autonomous agent decision-making:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│  Conversation #5 — Arjun Nair · Order #16 · CoolBreeze AC Voltage Stabilizer 5KVA      │
├───────────────────────────────────────────┬────────────────────────────────────────────┤
│  💬 Chat Transcript (Customer View)       │  ⚡ Live Agent Activity (Audit Log - SSE)  │
│                                           │                                            │
│  [Customer]                               │  [tool_call]  10:15 AM                     │
│  "I want a refund. Installation was       │  Calling tool get_order_details with       │
│   delayed and order is pending."          │  {'order_id': 16}                          │
│                                           │                                            │
│  [Sage (AI Agent)]                        │  [tool_result] 10:15 AM                    │
│  "I have submitted your request for       │  get_order_details returned: {'status':    │
│   Order #16 to our management team.       │   'pending', 'carrier': 'BlueDart'...}     │
│   After review, your request has been     │                                            │
│   denied. Refunds cannot be issued for    │  [manager] 10:15 AM                        │
│   delays while an order is pending..."    │  Case received for review: Order #16...    │
│                                           │  Decision: DENY_REFUND                     │
│                                           │                                            │
│                                           │  [final] 10:15 AM                          │
│                                           │  Support agent final reply dispatched.     │
└───────────────────────────────────────────┴────────────────────────────────────────────┘
```

### Dashboard Architecture & Mechanics
1. **Event Pub/Sub Queue (`support/event_queue.py`)**: An in-memory queue maps each `conversation_id` to active browser subscription queues.
2. **LangChain Middleware Interception (`@wrap_tool_call`)**: Automatically captures every tool entry and exit point, publishing JSON events (`tool_call`, `tool_result`, `manager`, `risk`, `final`) to the queue.
3. **Database Audit Persistence**: Simultaneously writes each event to the `AgentLog` table for historical auditability.
4. **SSE Event Stream (`/support/dashboard/stream/<id>/`)**: Django's `StreamingHttpResponse` keeps a lightweight persistent HTTP connection open, pushing events as structured SSE messages (`data: {...}\n\n`).
5. **Dynamic Frontend Rendering (`conversation_detail.html`)**: Vanilla JavaScript listens to the `EventSource`, updates the DOM dynamically, and displays visual spinners during multi-step reasoning.

---

## 13. Roadmap & Known Limitations

### Scaffolded Work-in-Progress Components
- **LangGraph State Graph Migration (`orders/graph/`)**:
  - `orders/graph/state.py` defines `SupportState`.
  - `orders/graph/nodes.py` wraps LangChain agent executions into graph nodes.
  - Future work includes completing `routing.py` and `workflow.py` to transition from nested tool-call execution to a compiled `StateGraph` with explicit conditional edges.

### Planned Enhancements
- **Phase 3 — Human-in-the-Loop (HITL)**: Implement interactive approval buttons within the supervisor dashboard for high-value refunds before final customer dispatch.
- **Phase 4 — Redis & Celery Async Pipeline**: Move background notifications, email alerts, and tracking status updates into Celery workers backed by Redis.
- **Dynamic Policy Ingestion**: Admin UI upload interface allowing store managers to upload new PDF policy documents directly to ChromaDB without server restarts.

---

## 14.Contributing


### Contributing
1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/agent-routing`).
3. Commit your changes (`git commit -m "Add conditional router for high-risk disputes"`).
4. Push to the branch (`git push origin feature/agent-routing`).
5. Open a Pull Request.
