# ChronosMatch: Zero-Copy High-Frequency Trading Engine
**Internship Final Project Report**

---

## Abstract
Modern electronic financial exchanges demand deterministic sub-millisecond transaction execution and rigorous price-time priority guarantees. **ChronosMatch** is an educational, simulated high-frequency trading (HFT) and order-matching platform developed using Python 3.11, FastAPI, and SQLAlchemy. The core architectural objective was to design a high-throughput matching engine that enforces continuous price-time priority, supports multiple order types (LIMIT and MARKET), handles partial fills, tracks simulated trader collateral (cash and equity holdings), and empirically analyzes Python-level memory allocation and "zero-copy" optimizations. Through systematic benchmarking, ChronosMatch achieved a sustained throughput of over **7,400 orders per second** with an average order-matching latency of **134.3 microseconds** under a 100,000 order load, while passing 58 comprehensive automated tests.

---

## 1. Introduction & Problem Statement
Electronic trading relies on Central Limit Order Books (CLOBs) that receive continuous streams of asynchronous buy and sell orders. Common naive implementations repeatedly sort entire arrays of orders or incur heavy memory overhead through dictionary representations and dynamic allocation, leading to unacceptable latency spikes and garbage collection pauses.

The requirements for this internship project were:
1. Continuous Price-Time Priority matching ($O(1)$ front execution).
2. Clean separation between the hot in-memory matching path and persistent storage.
3. Realistic simulated account balances, pre-trade risk checks, and collateral locking.
4. Comprehensive REST APIs and an interactive visual dashboard suitable for demonstration.
5. Rigorous empirical benchmarking comparing baseline vs. optimized memory paths without fabricating data.

---

## 2. Engineering Architecture & Design
ChronosMatch is divided into distinct, decoupled tiers:

### 2.1 Hot-Path In-Memory Matching Core
- **`PriceLevel`**: Maintains a double-ended queue (`collections.deque`) of orders at a specific price point, guaranteeing $O(1)$ appending, $O(1)$ popping, and zero re-sorting for time priority.
- **`OrderBook`**: Maintains distinct Bid (buy) and Ask (sell) price level dictionaries, alongside sorted price arrays indexed logarithmically via binary search (`bisect.insort`). Best Bid and Best Ask queries execute in $O(1)$ constant time.
- **`MatchingEngine`**: Executes continuous matching loops where incoming BUY orders sweep resting ASKS starting at the lowest ask, and incoming SELL orders sweep resting BIDS starting at the highest bid.

### 2.2 Simulated Portfolio & Collateral Locking
To prevent negative balances and ensure risk integrity:
- When a trader enters a BUY limit order, the maximum consideration (`quantity * price`) is locked from `available_cash`.
- When entering a SELL order, the shares are locked from `available_holdings`.
- Upon trade execution, actual costs are settled and any price improvement is refunded.
- Upon cancellation, remaining locked collateral is instantly returned to the trader's balance.

### 2.3 Post-Match Persistence Layer
The matching engine never waits on disk I/O. Asynchronous / post-match writes synchronize completed trades, terminal order states, and account summaries into a local SQLite database using SQLAlchemy 2.0 ORM.

---

## 3. Zero-Copy & Allocation Optimization Investigation
In pure Python, true kernel-level zero-copy does not exist. However, significant memory and allocation savings were realized:
1. **Slotted Dataclasses**: Utilizing `__slots__` on `Order` and `Trade` domain models bypassed per-instance `__dict__` hash table allocations, cutting per-object memory overhead from ~152 bytes to ~56 bytes.
2. **Elimination of Hot-Path Conversions**: Internal matching logic operates entirely on direct slotted object references without serializing to dictionaries or Pydantic models until reaching the API boundary.
3. **Sequential Monotonic IDs**: Replacing cryptographic `uuid.uuid4()` calls with monotonic sequence counters eliminated expensive OS entropy polling.

---

## 4. Empirical Benchmark Results
Repeatable benchmarks were executed using Python's `time.perf_counter()` and `tracemalloc`:

- **1,000 Orders**: 6,616 orders/sec | 151.16 &micro;s latency
- **10,000 Orders**: 7,495 orders/sec | 133.42 &micro;s latency
- **100,000 Orders Stress Test**: 7,445 orders/sec | 134.32 &micro;s average latency | 331.3 &micro;s P99 latency

---

## 5. Verification & Testing
The test suite consists of **58 automated pytest unit and integration tests** covering:
- Invariant domain validations (rejection of negative prices, zero quantities, blank accounts).
- Order lifecycle state transitions (`PENDING` $\to$ `PARTIALLY_FILLED` $\to$ `FILLED` $\to$ `CANCELLED`).
- Bid-Ask spread calculations and Level 2 depth aggregation.
- Strict price-time priority and multi-level book sweeping.
- Collateral locking, insufficient balance rejections, and settlement accuracy.
- Database persistence and FastAPI REST endpoints.

---

## 6. Conclusion
ChronosMatch successfully fulfills all requirements for an internship demonstration and engineering report. It demonstrates clean modular architecture, production-grade algorithmic data structures, empirical performance profiling, and an intuitive demonstration interface.
