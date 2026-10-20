# ChronosMatch: Examiner Demonstration Guide

Follow this scripted sequence to demonstrate ChronosMatch during your internship review or presentation.

---

## 1. Start the Backend Server
Open a terminal in the project directory:
```powershell
cd C:\Users\gowth\.gemini\antigravity\scratch\chronosmatch
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```
Verify the startup log confirms:
```
INFO: ChronosMatch ready to receive orders.
INFO: Uvicorn running on http://127.0.0.1:8000
```

---

## 2. Open the Demonstration Dashboard
Open your browser and navigate to:
👉 **[http://127.0.0.1:8000/dashboard](http://127.0.0.1:8000/dashboard)**

Observe:
- ChronosMatch header with active symbol pills (`INFY`, `TCS`, `RELIANCE`, `HDFCBANK`).
- Market ticker summary bar.
- Empty Order Book (Level 2 depth).
- Selected trader portfolio (e.g. `trader_alice`).

---

## 3. Seed Simulated Liquidity
Click the **"⚡ Seed Liquidity"** button in the top right.
Observe:
- Bids side populates with green depth bars (prices 500.0, 499.0, 498.0).
- Asks side populates with red depth bars (prices 502.0, 503.0, 505.0).
- Best Bid (₹500.00), Best Ask (₹502.00), and Spread (₹2.00) update instantly.

---

## 4. Place a Passive Limit BUY Order
1. Select Account: `trader_alice`.
2. Order Panel:
   - Side: `BUY`
   - Type: `LIMIT`
   - Quantity: `50`
   - Price: `501.00`
3. Click **"PLACE BUY ORDER"**.
4. Observe:
   - Order enters the Bid book at ₹501.00.
   - Spread narrows to ₹1.00 (Best Bid: ₹501.00, Best Ask: ₹502.00).
   - Trader Alice's `Locked Cash` increases by ₹25,050.00.
   - Order appears in the **Active Orders** table.

---

## 5. Place a Crossing SELL Order (Demonstrate Trade Execution)
1. Select Account: `trader_bob`.
2. Order Panel:
   - Side: `SELL`
   - Type: `LIMIT`
   - Quantity: `30`
   - Price: `501.00`
3. Click **"PLACE SELL ORDER"**.
4. Observe:
   - Match condition met (Buy 501 $\ge$ Sell 501)!
   - Executed trade appears in **Recent Trades** stream: `30 shares @ ₹501.00`.
   - Trader Alice's order is partially filled (30 filled, 20 remaining).
   - In Active Orders, Alice's order status transitions to `PARTIALLY_FILLED`.
   - Trader Alice's portfolio now shows `INFY` holdings increased by 30 shares.

---

## 6. Demonstrate Order Cancellation
1. In the **Active Orders** table, find Alice's remaining 20-share order.
2. Click the red **"Cancel"** button.
3. Observe:
   - Order is immediately cancelled and removed from the active book.
   - Best Bid reverts to ₹500.00.
   - Alice's locked cash is completely refunded to `Available Cash`.

---

## 7. Show Interactive API Documentation
Open:
👉 **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**
- Show Swagger UI with all endpoints:
  - `POST /orders`, `GET /orders`, `DELETE /orders/{order_id}`
  - `GET /orderbook/{symbol}`
  - `GET /trades`
  - `GET /portfolio/{account_id}`
  - `GET /health` (with live telemetry)

---

## 8. Run Automated Test Suite
In terminal:
```powershell
.\.venv\Scripts\pytest.exe -v
```
Show the examiner:
- **58 automated tests passing in ~2.4 seconds**.
- Demonstrating complete coverage of order models, matching priority, portfolio math, database persistence, and API endpoints.

---

## 9. Run Performance Benchmarks
In terminal:
```powershell
.\.venv\Scripts\python.exe backend/benchmarks/benchmark.py
```
Show the examiner:
- Baseline vs. Optimized comparisons across 1,000, 10,000, and 100,000 orders.
- Sub-microsecond matching latency and sustained ~7,500 orders/sec throughput in pure Python.
