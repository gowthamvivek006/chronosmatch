# ChronosMatch: Zero-Copy High-Frequency Trading Engine

> **Educational & Simulated Trading Engine for Python Development Internship**  
> Built for project review, examiner demonstration, technical project report, and PPT defense.

---

## 📌 Disclaimer
- **Simulated Trading Only**: ChronosMatch does NOT connect to real stock exchanges and does NOT execute real financial transactions.
- All currency values, stock tickers, order queues, and account balances are strictly simulated in-memory and in local database storage.

---

## 🚀 Key Features & Architectural Highlights
- **Continuous Price-Time Priority Matching Engine**:
  - Highest Bid and Lowest Ask matching priority.
  - Double-ended queues (`collections.deque`) guaranteeing $O(1)$ FIFO order at identical price levels.
  - Multi-level book sweeping and passive maker price determination.
  - LIMIT and MARKET order support with liquidity exhaustion handling.
- **In-Memory Limit Order Book**:
  - Logarithmic price level indexing ($O(\log K)$) via binary search (`bisect`), avoiding full $O(N \log N)$ order re-sorting.
  - $O(1)$ constant-time best bid and best ask lookups.
  - Constant-time $O(1)$ order lookup and cancellation.
  - Instantaneous Level 2 depth and bid-ask spread aggregation.
- **Simulated Risk & Portfolio Management**:
  - Pre-trade collateral locking for cash and share inventory.
  - Instant trade settlement, balance adjustment, and price-improvement refunds.
  - Collateral release upon order cancellation.
- **Zero-Copy & Memory Optimization**:
  - Slotted dataclasses (`__slots__`) eliminating `__dict__` hash table overhead (~60% memory savings per order).
  - Zero intermediate dict/JSON conversions inside the critical matching loop.
  - Sequential monotonic ID generation avoiding OS entropy bottlenecks.
- **FastAPI REST API**:
  - Endpoints for orders, Level 2 orderbook depth, trade execution history, and portfolios.
  - Interactive Swagger OpenAPI documentation at `/docs`.
- **Interactive Demonstration Dashboard**:
  - High-tech financial terminal UI with **104 active Indian equities** (NIFTY 50 & sector leaders) searchable via `Ctrl+K` / `/`.
  - **Interactive Level 2 Order Book** with auto-seeded liquidity, cumulative depth bars, bid/ask market pressure gauge, mid-price & spread analytics, and 1-click order prefill.
  - **Chronos AI Copilot** integrated both inline and as a floating assistant for live market quotes, order book analysis, portfolio checks, and 1-click order staging.
  - Email/password login overlay with 1-click demo trader profiles (`trader_alice`, `trader_bob`, `demo_trader`).
- **Automated Verification & Repeatable Benchmarking**:
  - **73 automated pytest tests** covering domain logic, engine invariants, auth, assistant, liquidity seeding, and REST APIs.
  - Repeatable benchmark suite measuring 1K, 10K, and 100K orders with throughput and latency percentiles (P99).

---

## 🛠️ Technology Stack
- **Language**: Python 3.11+
- **REST Framework**: FastAPI & Starlette
- **Server**: Uvicorn
- **Validation**: Pydantic v2 & Pydantic-Settings
- **Persistence**: SQLite with SQLAlchemy 2.0 ORM
- **Testing**: Pytest & HTTPX
- **Profiling**: `time.perf_counter()`, `time.perf_counter_ns()`, `tracemalloc`
- **Dashboard**: HTML5, Vanilla JavaScript, CSS3 (JetBrains Mono)

---

## 🚦 Quick Start Guide

### 1. Prerequisites
- Python 3.11 or higher
- Git

### 2. Environment Setup
```powershell
# Navigate to the project root
cd chronosmatch

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Install requirements
pip install -r backend\requirements.txt
```

### 3. Run the Backend & Dashboard
```powershell
.\.venv\Scripts\python.exe run.py
```
- **Demonstration Dashboard**: [http://127.0.0.1:8000/dashboard](http://127.0.0.1:8000/dashboard)
- **Interactive Swagger API Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Health & Telemetry**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

### 4. Run Automated Tests
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```
*(Runs 73 comprehensive automated tests across all components).*

### 5. Run Performance Benchmarks
```powershell
.\.venv\Scripts\python.exe backend/benchmarks/benchmark.py
```
*(Runs 1K, 10K, and 100K order benchmarks measuring throughput, average latency, and P99 latency).*

---

## ☁️ Deployment Guide

ChronosMatch includes ready-to-use deployment configurations (`Dockerfile`, `render.yaml`, `Procfile`, `runtime.txt`, and `run.py` with dynamic `$PORT` binding):

### Option A: Deploy to Render (1-Click Blueprint)
1. Push this repository to GitHub.
2. Go to [Render Dashboard](https://dashboard.render.com/) -> **New +** -> **Blueprint** (or **Web Service**).
3. Connect your GitHub repo (`render.yaml` is automatically detected):
   - **Build Command**: `pip install -r backend/requirements.txt`
   - **Start Command**: `python run.py`
   - **Health Check Path**: `/health`

### Option B: Deploy to Railway / Heroku
- Uses `Procfile` (`web: uvicorn main:app --app-dir backend --host 0.0.0.0 --port ${PORT:-8000}`) and `runtime.txt` automatically.
- Simply connect your GitHub repo and deploy.

### Option C: Deploy via Docker (Fly.io, Google Cloud Run, VPS, or Local)
```bash
docker build -t chronosmatch .
docker run -p 8000:8000 chronosmatch
```

---

## 📚 Project Documentation
- [docs/architecture.md](docs/architecture.md) – Detailed system architecture, component breakdown, and Mermaid diagrams.
- [docs/benchmark_report.md](docs/benchmark_report.md) – Empirical benchmark results, baseline comparison, and zero-copy investigation.
- [docs/api_documentation.md](docs/api_documentation.md) – Complete REST API reference, request/response models, and status codes.
- [docs/database.md](docs/database.md) – SQLite schema and Entity-Relationship Diagram (ERD).
- [docs/project_report.md](docs/project_report.md) – Comprehensive internship final project report.
- [docs/presentation_slides.md](docs/presentation_slides.md) – 12-slide presentation deck and speaker notes for PPT defense.
- [docs/demo_guide.md](docs/demo_guide.md) – Step-by-step scripted examiner demonstration flow.

---

## 📈 Roadmap & Phase Status
- [x] **Phase 1: Project Setup & Baseline Environment**
- [x] **Phase 2: Order Models & Validation**
- [x] **Phase 3: Order Book (Bids/Asks, Depth, Spread)**
- [x] **Phase 4: Matching Engine (Price-Time Priority)**
- [x] **Phase 5: Trade Execution & Partial Fills**
- [x] **Phase 6: Order Cancellation**
- [x] **Phase 7: Account & Portfolio System**
- [x] **Phase 8: Database & Persistence Layer**
- [x] **Phase 9: FastAPI REST Endpoints**
- [x] **Phase 10: Interactive Dashboard**
- [x] **Phase 11: Comprehensive Test Suite (73 Tests Passed)**
- [x] **Phase 12: Performance Benchmarking**
- [x] **Phase 13: Zero-Copy & Allocation Optimization**
- [x] **Phase 14: Integration Testing**
- [x] **Phase 15: Documentation & Report Materials**
- [x] **Phase 16: 104 Equities, AI Trading Copilot, Live Level 2 Order Book & Cloud Deployment Ready**
