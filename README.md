# ChronosMatch: Zero-Copy High-Frequency Trading Engine

> **Educational & Simulated Trading Engine**  
> Built for Python Development Internship Demonstration, Project Report, and PPT.

---

## 📌 Disclaimer
- **Simulated Trading Only**: ChronosMatch does NOT connect to real stock exchanges and does NOT execute real financial transactions.
- All currency values, stock tickers, order queues, and account balances are strictly simulated in-memory and in local database storage.

---

## 🚀 Overview
**ChronosMatch** is a high-performance simulated trading and order-matching engine designed to demonstrate the mechanics of modern electronic financial exchanges. At its core is a nanosecond-conscious, price-time priority matching engine, combined with simulated account balance tracking, order book depth visualization, and benchmarking instrumentation.

### Key Highlights
- **Price-Time Priority Matching Engine**: Strict matching conditions (Buy Price $\ge$ Sell Price) with FIFO execution at equal price levels.
- **In-Memory Order Book**: Efficient bid/ask hierarchy with $O(1)$ / logarithmic level lookups.
- **Zero-Copy & Memory Optimization Path**: Empirical profiling, comparison of baseline vs. optimized allocation, object reuse, and memory overhead minimization.
- **FastAPI REST API**: Comprehensive OpenAPI/Swagger endpoints for order routing, order book depth, trade history, and account balances.
- **Real-Time Interactive Dashboard**: Clean, responsive demonstration interface for placing orders, observing order book depth, trade ticks, and live engine latency.
- **Repeatable Benchmarking Suite**: Quantitative throughput (orders/sec) and latency (microseconds) measurement across 1K, 10K, and 100K orders.

---

## 🏗️ Architecture

```
chronosmatch/
│
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI route controllers
│   │   ├── core/         # Configuration and structured logging
│   │   ├── database/     # SQLAlchemy SQLite persistence layer
│   │   ├── matching/     # In-memory order book & matching engine core
│   │   ├── models/       # Domain and database models
│   │   ├── schemas/      # Pydantic request/response schemas
│   │   ├── services/     # Order, trading, and account services
│   │   └── utils/        # Timing, profiling, and helper utilities
│   │
│   ├── tests/            # Comprehensive pytest test suite
│   ├── benchmarks/       # Benchmarking scripts and performance profilers
│   ├── requirements.txt  # Python package dependencies
│   └── main.py           # Application entrypoint
│
├── frontend/             # Demonstration dashboard
├── docs/                 # Architecture, API, and project report docs
├── .gitignore            # Git exclusion rules
└── README.md             # Project documentation
```

---

## 🛠️ Technology Stack
- **Language**: Python 3.11+
- **Framework**: FastAPI (Asynchronous REST API)
- **Validation**: Pydantic v2
- **Database**: SQLite with SQLAlchemy 2.0 ORM
- **Testing**: pytest & HTTPX
- **Benchmarking**: `time.perf_counter()` and Python profiling tools

---

## 🚦 Getting Started

### 1. Prerequisites
- Python 3.11 or higher
- Git

### 2. Environment Setup
```powershell
# Navigate to the project root
cd chronosmatch

# Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r backend\requirements.txt
```

### 3. Run the Backend Server
```powershell
# From the backend directory
cd backend
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```
- Interactive Swagger API Documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Health Check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

### 4. Run the Test Suite
```powershell
cd backend
pytest -v
```

---

## 📈 Roadmap & Development Phases
1. [x] **Phase 1: Project Setup & Baseline Environment**
2. [ ] **Phase 2: Order Models & Validation**
3. [ ] **Phase 3: Order Book (Bids/Asks, Depth, Spread)**
4. [ ] **Phase 4: Matching Engine (Price-Time Priority)**
5. [ ] **Phase 5: Trade Execution & Partial Fills**
6. [ ] **Phase 6: Order Cancellation**
7. [ ] **Phase 7: Account & Portfolio System**
8. [ ] **Phase 8: Database & Persistence Layer**
9. [ ] **Phase 9: FastAPI REST Endpoints**
10. [ ] **Phase 10: Interactive Dashboard**
11. [ ] **Phase 11: Comprehensive Test Suite**
12. [ ] **Phase 12: Performance Benchmarking**
13. [ ] **Phase 13: Zero-Copy & Allocation Optimization**
14. [ ] **Phase 14: End-to-End Integration Testing**
15. [ ] **Phase 15: Documentation & Report Materials**
16. [ ] **Phase 16: Final Demonstration Preparation**
