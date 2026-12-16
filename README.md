<div align="center">

# 🤖 Multi-Agent Customer Support System

An autonomous **3-Tier Multi-Agent Customer Support & Decision Platform** built with **Django**, **LangChain**, **Google Gemini**, and **ChromaDB**.

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Django 6.0](https://img.shields.io/badge/django-6.0-092E20.svg?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![LangChain](https://img.shields.io/badge/LangChain-1.3+-1C3C3C.svg?logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Google Gemini](https://img.shields.io/badge/Google%20Gemini-Flash%203.6-4285F4.svg?logo=google&logoColor=white)](https://ai.google.dev/)
[![PostgreSQL 16](https://img.shields.io/badge/PostgreSQL-16-336791.svg?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20Store-FF6F00.svg)](https://www.trychroma.com/)
[![Docker Compose](https://img.shields.io/badge/Docker%20Compose-Enabled-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com/)
[![Bootstrap 5](https://img.shields.io/badge/Bootstrap-5.3-7952B3.svg?logo=bootstrap&logoColor=white)](https://getbootstrap.com/)

<br/>

[![OctoCounts](https://api.octocounts.com/badge/hima97u/multi-agent-customer-support/branch/main)](https://octocounts.com/github/hima97u/multi-agent-customer-support/tree/main?analysis=%7B%22ignoredDirs%22%3A%5B%5D%2C%22ignoredLanguages%22%3A%5B%5D%2C%22profile%22%3A%22default%22%2C%22includeDocs%22%3Afalse%2C%22includeTests%22%3Afalse%2C%22includeGenerated%22%3Afalse%7D)

</div>

---

## 📖 Overview

Built for **Roger Store**, this platform replaces scripted customer service bots with a collaborative network of specialized AI agents. Customers interact with an order-aware chat assistant that checks live tracking, retrieves store policies via **RAG**, escalates refund disputes to an AI manager, and runs automated fraud risk checks—all while streaming a live audit trail to a supervisor dashboard via **Server-Sent Events (SSE)**.

The Multi-Agent Customer Support System replaces static scripted bots with a collaborative network of specialized AI agents designed for Roger Store (a consumer electronics retail brand). Customers interact with a front-line AI support assistant via an interactive portal tied directly to their live orders.

The platform coordinates three distinct agents: **Sage** (Front-line Tier-1 Support), **Brimstone** (Senior Support Manager), and **Cypher** (Fraud Risk Analyst). Instead of hardcoded if-else routing, the agents use tool calling and nested delegation to review customer order history, consult real-time tracking data, query an embedded vector store for warranty/refund policies, evaluate dispute summaries, and calculate customer fraud risk metrics before rendering decisions.

For operational transparency, the system includes a real-time Decision-Monitoring Dashboard for support supervisors. Powered by Server-Sent Events (SSE) and LangChain tool middleware, the dashboard provides a live audit trail that streams every prompt, database lookup, policy retrieval, inter-agent handoff, and final reasoning step as it happens in real time.

---

## ✨ Key Features

- **3-Tier Hierarchical Agents**: Automated delegation across front-line support (**Sage**), managerial arbitration (**Brimstone**), and fraud risk profiling (**Cypher**).
- **Agent-as-a-Tool Orchestration**: Higher-tier agents run as tools within lower-tier reasoning loops without losing customer conversation context.
- **RAG Policy Search**: Semantic search over store PDFs (`refund_policy.pdf`, `warranty_policy.pdf`, `product_faq.pdf`) indexed in **ChromaDB**.
- **Live Supervisor Dashboard**: Real-time split-pane audit stream powered by **SSE** and LangChain tool middleware (`@wrap_tool_call`) with zero polling.
- **Persistent Audit & Memory**: Stateful sessions via `InMemorySaver` alongside PostgreSQL logging for orders, refunds, conversations, and agent actions (`AgentLog`).

---

## 🤖 Agent Hierarchy

| Agent | Tier | Role | Core Responsibilities |
| :--- | :---: | :--- | :--- |
| **Sage** | Tier 1 | Front-Line Support | Handles inquiries, checks order/tracking status, queries RAG policy docs, and escalates refund disputes. |
| **Brimstone** | Tier 2 | Support Manager | Reviews escalated cases, applies policy exceptions, consults fraud risk, and approves or denies refunds. |
| **Cypher** | Tier 3 | Fraud Risk Analyst | Evaluates 90-day refund frequency and refund-to-order ratios to issue `LOW`, `MEDIUM`, or `HIGH` risk verdicts. |

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend Web Framework** | Django 6.0.7 | Core application server, ORM, URL routing, user authentication, and admin portal. |
| **Admin UI Theme** | django-jazzmin 3.0.5 | Modern, responsive interface for standard Django administration. |
| **AI & Agent Orchestration** | LangChain 1.3+ / LangGraph | Agent creation (`create_agent`), tool calling, conversational memory (`InMemorySaver`), and middleware. |
| **LLM Provider** | Google Gemini (`gemini-3.6-flash`) | Foundation language model powering reasoning, tool selection, and text generation. |
| **Vector Store / RAG** | ChromaDB 1.5.9 | Persistent vector database indexing policy documents with embedding similarity search. |
| **Relational Database** | PostgreSQL 16 (`psycopg` 3.3.4) | Primary ACID store for users, catalog products, orders, refunds, and agent audit trails. |
| **Real-Time Streaming** | Server-Sent Events (SSE) | Unidirectional live streaming of agent audit logs to the supervisor dashboard via Python `queue.Queue`. |
| **Containerization** | Docker & Docker Compose | Multi-container setup for local PostgreSQL and ChromaDB server instances. |
| **Frontend Presentation** | Bootstrap 5.3 + Vanilla JS | Lightweight, clean UI styling for customer order management and split-pane monitoring. |
| **Document Parsing** | `pypdf` 6.16.1 | Extracts raw text from company policy PDFs for vector chunking and embedding. |

---

## 📂 Project Structure

```text
multi-agent-customer-support/
├── ai_employee_main/        # Django settings, root URLs, ASGI/WSGI
├── orders/                  # Product, Order, RefundRequest models, views & fixtures
│   ├── graph/               # Work-in-progress LangGraph StateGraph scaffold
│   └── management/commands/ # Custom seed_data command
├── support/                 # Multi-agent runtime, tools, RAG & SSE views
│   ├── documents/           # Store policy PDFs for ChromaDB ingestion
│   ├── langchain_agents.py  # Sage, Brimstone & Cypher orchestration
│   ├── langchain_tools.py   # @tool wrappers & audit middleware
│   ├── rag.py               # ChromaDB document loader & vector search
│   └── event_queue.py       # In-memory pub/sub queue for SSE streaming
├── templates/               # Customer order portal & staff live dashboard UI
├── docker-compose.yml       # PostgreSQL & ChromaDB containers
├── populate_test_data.py    # Synthetic e-commerce & fraud scenario seeder
└── requirements.txt         # Python dependencies
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Docker & Docker Compose
- [Google Gemini API Key](https://aistudio.google.com/)

### 1. Clone & Configure Environment
```bash
git clone https://github.com/hima97u/multi-agent-customer-support.git
cd multi-agent-customer-support
cp .env.example .env
```

Update `.env` with your credentials:
```env
SECRET_KEY=your-django-secret-key
DEBUG=True
GEMINI_API_KEY=your-gemini-api-key
MODEL_NAME=gemini-3.6-flash

POSTGRES_DB=customer_support
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

CHROMA_HOST=localhost
CHROMA_PORT=8001
```

### 2. Start PostgreSQL & ChromaDB
```bash
docker compose up -d
```

### 3. Install Dependencies
```bash
python -m venv virtualEnv

# Windows (PowerShell)
.\virtualEnv\Scripts\Activate.ps1

# Linux / macOS
source virtualEnv/bin/activate

pip install -r requirements.txt
```

### 4. Migrate, Ingest Policy PDFs & Seed Data
```bash
python manage.py makemigrations
python manage.py migrate

# Index policy PDFs into ChromaDB
python -c "from support.rag import load_documents; load_documents()"

# Seed demo users, products, orders & fraud scenarios
python populate_test_data.py

# Optional: Create a staff superuser for the monitoring dashboard
python manage.py createsuperuser
```

### 5. Run the Server
```bash
python manage.py runserver 127.0.0.1:8000
```

### Access the App
- **Customer Portal**: `http://127.0.0.1:8000/orders/` *(Demo users: `rathan`, `priya`, `arjun` | Password: `qwerty@123`)*
- **Supervisor Dashboard**: `http://127.0.0.1:8000/support/dashboard/` *(Staff account required)*
- **Admin Portal**: `http://127.0.0.1:8000/admin/`

---

## 🔐 Environment Variables

All sensitive credentials and environment configurations are managed via `.env` using `python-decouple`.

| Variable | Type | Required | Description | Example |
| :--- | :--- | :---: | :--- | :--- |
| `SECRET_KEY` | string | Yes | Django secret key for cryptographic signing | `django-insecure-k3y-eX@mpl3...` |
| `DEBUG` | boolean | No | Enables Django debug mode (`True` for dev, `False` for prod; defaults to `False`) | `True` |
| `GEMINI_API_KEY` | string | Yes | Google Gemini API key | `AIzaSyD...` |
| `MODEL_NAME` | string | Yes | Gemini model identifier | `gemini-3.6-flash` |
| `POSTGRES_DB` | string | Yes | PostgreSQL database name | `customer_support` |
| `POSTGRES_USER` | string | Yes | PostgreSQL database username | `postgres` |
| `POSTGRES_PASSWORD` | string | Yes | PostgreSQL database password | `postgres` |
| `POSTGRES_HOST` | string | No | PostgreSQL host address (defaults to `localhost`) | `localhost` |
| `POSTGRES_PORT` | integer | No | PostgreSQL port (defaults to `5432`) | `5432` |
| `CHROMA_HOST` | string | No | ChromaDB service host (defaults to `localhost`) | `localhost` |
| `CHROMA_PORT` | integer | No | ChromaDB service port (defaults to `8001`) | `8001` |

---

## 🔌 Key Endpoints

| Method | Endpoint | Description | Access |
| :--- | :--- | :--- | :--- |
| `GET` | `/orders/` | List logged-in customer's orders | Authenticated |
| `GET` | `/orders/<order_id>/` | Order details with live AI support chat | Order Owner |
| `POST` | `/support/chat/<order_id>/` | Send customer message and run multi-agent turn | Order Owner |
| `GET` | `/support/dashboard/` | Supervisor overview of all conversations | Staff Only |
| `GET` | `/support/dashboard/<conv_id>/` | Split-pane chat transcript & live audit trail | Staff Only |
| `GET` | `/support/dashboard/stream/<conv_id>/` | SSE stream pushing live tool & agent events | Staff Only |

---

## 🗺️ Roadmap

- **LangGraph Migration**: Complete `orders/graph/` to move from nested tool delegation to a compiled `StateGraph` with explicit conditional edges.
- **Human-in-the-Loop (HITL)**: Add supervisor approval buttons in the dashboard for high-value refund decisions.
- **Async Workers**: Offload email alerts and tracking syncs to Celery + Redis.

---

## 🤝 Contributing

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/your-feature`).
3. Commit your changes (`git commit -m "Add your feature"`).
4. Push to the branch (`git push origin feature/your-feature`).
5. Open a Pull Request.
