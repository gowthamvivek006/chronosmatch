# ChronosMatch Database Specification

ChronosMatch employs SQLite via SQLAlchemy 2.0 ORM for post-match persistence.

```mermaid
erDiagram
    ACCOUNTS ||--o{ HOLDINGS : owns
    ACCOUNTS ||--o{ ORDERS : submits
    ORDERS ||--o{ TRADES : generates
    
    ACCOUNTS {
        string account_id PK
        float cash_balance
        float locked_cash
        float created_at
    }

    HOLDINGS {
        int id PK
        string account_id FK
        string symbol
        int quantity
        int locked_quantity
    }

    ORDERS {
        string order_id PK
        string trader_id FK
        string symbol
        string side
        string order_type
        int quantity
        int remaining_quantity
        float price
        float timestamp
        string status
    }

    TRADES {
        string trade_id PK
        string symbol
        string buy_order_id FK
        string sell_order_id FK
        string buyer_id
        string seller_id
        int quantity
        float execution_price
        float total_value
        float timestamp
        string maker_order_id
        string taker_order_id
    }
```

---

## 1. Table Definitions

### `accounts`
Stores trader cash balances and locked collateral.
- `account_id` (VARCHAR(50), Primary Key)
- `cash_balance` (FLOAT): Total liquid cash
- `locked_cash` (FLOAT): Cash committed to active limit buy orders
- `created_at` (FLOAT): Epoch creation timestamp

### `holdings`
Stores share inventory per trader and symbol.
- `id` (INTEGER, Primary Key, Autoincrement)
- `account_id` (VARCHAR(50), Indexed)
- `symbol` (VARCHAR(15), Indexed)
- `quantity` (INTEGER): Total shares held
- `locked_quantity` (INTEGER): Shares committed to active limit sell orders

### `orders`
Audit log of all placed, resting, and completed orders.
- `order_id` (VARCHAR(64), Primary Key)
- `trader_id` (VARCHAR(50), Indexed)
- `symbol` (VARCHAR(15), Indexed)
- `side` (VARCHAR(10)): `BUY` or `SELL`
- `order_type` (VARCHAR(10)): `LIMIT` or `MARKET`
- `quantity` (INTEGER)
- `remaining_quantity` (INTEGER)
- `price` (FLOAT, Nullable)
- `timestamp` (FLOAT)
- `status` (VARCHAR(20)): `PENDING`, `PARTIALLY_FILLED`, `FILLED`, `CANCELLED`, `REJECTED`

### `trades`
Immutable execution record generated whenever matching conditions cross.
- `trade_id` (VARCHAR(64), Primary Key)
- `symbol` (VARCHAR(15), Indexed)
- `buy_order_id` (VARCHAR(64), Indexed)
- `sell_order_id` (VARCHAR(64), Indexed)
- `buyer_id` (VARCHAR(50))
- `seller_id` (VARCHAR(50))
- `quantity` (INTEGER)
- `execution_price` (FLOAT)
- `total_value` (FLOAT)
- `timestamp` (FLOAT)
- `maker_order_id` (VARCHAR(64))
- `taker_order_id` (VARCHAR(64))
