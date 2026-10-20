# ChronosMatch System Architecture

## 1. Architectural Overview
ChronosMatch is organized as a layered, modular high-performance financial simulation system.

```mermaid
flowchart TD
    subgraph Client ["Client Layer"]
        Dashboard["Web Dashboard (HTML5 / Vanilla JS)"]
        Swagger["FastAPI OpenAPI / Swagger UI"]
    end

    subgraph API ["Gateway Layer (FastAPI)"]
        OrderRoutes["/orders (POST, GET, DELETE)"]
        MarketRoutes["/orderbook, /market, /trades"]
        PortfolioRoutes["/portfolio, /accounts"]
    end

    subgraph Service ["Service Orchestration"]
        OrderService["OrderService"]
        PortfolioService["PortfolioService (Collateral Locking)"]
    end

    subgraph HotPath ["High-Speed In-Memory Hot Path"]
        MatchingEngine["MatchingEngine (Price-Time Priority)"]
        OrderBook["OrderBook (Bid & Ask Hierarchies)"]
        PriceLevel["PriceLevel (FIFO deque)"]
        SlottedModels["Slotted Models (Order, Trade)"]
    end

    subgraph Persistence ["Decoupled Persistence Layer"]
        DBRepo["DatabaseRepository"]
        SQLite[(SQLite / SQLAlchemy 2.0)]
    end

    Dashboard --> API
    Swagger --> API
    API --> Service
    OrderService --> PortfolioService
    OrderService --> MatchingEngine
    MatchingEngine --> OrderBook
    OrderBook --> PriceLevel
    MatchingEngine --> SlottedModels
    OrderService -.-> DBRepo
    DBRepo -.-> SQLite
```

---

## 2. Component Design

### 2.1 Slotted Domain Models (`app/models/`)
- **`Order`**: Slotted dataclass with monotonic sequence ID, supporting full lifecycle states (`PENDING`, `PARTIALLY_FILLED`, `FILLED`, `CANCELLED`, `REJECTED`).
- **`Trade`**: Slotted dataclass capturing execution price, matched quantity, buyer, seller, and maker/taker roles.
- **`Account`**: Tracks cash balance, locked cash collateral, share holdings, and locked share collateral.

### 2.2 Price-Time Priority Matching Engine (`app/matching/`)
- **Price Priority**:
  - Highest buy price matched first against resting asks.
  - Lowest sell price matched first against resting bids.
- **Time Priority**:
  - Orders at the identical price level are queued in a double-ended queue (`collections.deque`), guaranteeing exact FIFO execution order.
- **Execution Price**:
  - Passive maker order sets the transaction price, rewarding passive liquidity providers.
- **Market Orders**:
  - Match aggressively across depth until satisfied or available opposite-side liquidity is exhausted; any unfulfilled remainder is immediately cancelled.

### 2.3 Simulated Risk & Collateral Management (`app/services/portfolio_service.py`)
- **Cash Locking**: When a BUY limit order is submitted, `quantity * price` is moved from `available_cash` into `locked_cash`.
- **Holdings Locking**: When a SELL order is submitted, the asset shares are moved into `locked_holdings`.
- **Settlement**: Upon match execution, buyer receives shares and pays execution price; seller receives cash and delivers shares. Any price improvement is automatically refunded to the buyer's available cash.
- **Cancellation**: Unmatched open volume is released back to available balances immediately.

### 2.4 Decoupled Persistence (`app/database/`)
- Matching engine runs strictly in RAM.
- Completed order state transitions and executed trades are saved post-match to SQLite using SQLAlchemy 2.0 ORM models (`AccountDB`, `OrderDB`, `TradeDB`, `HoldingDB`).
