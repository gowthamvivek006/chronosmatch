# ChronosMatch REST API Specification

Base URL: `http://127.0.0.1:8000`  
Swagger Interactive UI: `http://127.0.0.1:8000/docs`  
ReDoc UI: `http://127.0.0.1:8000/redoc`

---

## 1. Orders API

### `POST /orders`
Place a new LIMIT or MARKET order into the engine.

#### Request Body
```json
{
  "trader_id": "trader_alice",
  "symbol": "INFY",
  "side": "BUY",
  "order_type": "LIMIT",
  "quantity": 100,
  "price": 500.0
}
```

#### Response `201 Created`
```json
{
  "order_id": "ord_101",
  "trader_id": "trader_alice",
  "symbol": "INFY",
  "side": "BUY",
  "order_type": "LIMIT",
  "quantity": 100,
  "remaining_quantity": 40,
  "filled_quantity": 60,
  "price": 500.0,
  "timestamp": 1729420000.123,
  "sequence": 101,
  "status": "PARTIALLY_FILLED"
}
```

---

### `GET /orders`
List recent and active orders with optional filtering.

#### Query Parameters
- `symbol` (optional string): e.g. `INFY`
- `limit` (optional integer, default `50`): max results to return

---

### `GET /orders/{order_id}`
Retrieve status and execution details for a single order.

---

### `DELETE /orders/{order_id}`
Cancel an active resting order from the book and release collateral.

#### Response `200 OK`
```json
{
  "order_id": "ord_101",
  "symbol": "INFY",
  "status": "CANCELLED",
  "remaining_quantity": 40,
  "message": "Order successfully cancelled."
}
```

---

## 2. Market Data API

### `GET /orderbook/{symbol}`
Retrieve Level 2 order book depth, best bid, best ask, and spread.

#### Response `200 OK`
```json
{
  "symbol": "INFY",
  "best_bid": 500.0,
  "best_ask": 502.5,
  "spread": 2.5,
  "total_bid_volume": 450,
  "total_ask_volume": 320,
  "bids": [
    { "price": 500.0, "quantity": 150, "order_count": 2 },
    { "price": 498.5, "quantity": 300, "order_count": 3 }
  ],
  "asks": [
    { "price": 502.5, "quantity": 120, "order_count": 1 },
    { "price": 504.0, "quantity": 200, "order_count": 2 }
  ]
}
```

---

### `GET /market/{symbol}`
Retrieve market ticker overview (last traded price, 24h volume, spread).

---

### `GET /trades`
Retrieve recent trade executions.

#### Query Parameters
- `symbol` (optional string)
- `limit` (optional integer, default `50`)

---

## 3. Account & Portfolio API

### `GET /portfolio/{account_id}`
Retrieve cash balances and valued equity positions.

#### Response `200 OK`
```json
{
  "account_id": "trader_alice",
  "cash_balance": 185000.0,
  "locked_cash": 15000.0,
  "available_cash": 170000.0,
  "total_market_value": 245000.0,
  "positions": [
    {
      "symbol": "INFY",
      "quantity": 120,
      "locked_quantity": 0,
      "available_quantity": 120,
      "last_price": 500.0,
      "market_value": 60000.0
    }
  ]
}
```

---

### `POST /accounts`
Create or re-seed a simulated trading account.

#### Request Body
```json
{
  "account_id": "demo_user",
  "initial_cash": 100000.0,
  "initial_holdings": { "INFY": 50, "TCS": 25 }
}
```

---

## 4. Health & Telemetry API

### `GET /health`
Verify server vitality and retrieve real-time matching engine metrics.

#### Response `200 OK`
```json
{
  "status": "healthy",
  "service": "ChronosMatch",
  "version": "0.1.0",
  "telemetry": {
    "orders_processed": 1250,
    "trades_generated": 840,
    "avg_matching_latency_ns": 42500,
    "avg_matching_latency_us": 42.5
  }
}
```
