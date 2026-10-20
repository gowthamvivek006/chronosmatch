"""Simulated trading account and portfolio domain model."""
from dataclasses import dataclass, field
from typing import Dict
from app.core.exceptions import InsufficientFundsError, InsufficientHoldingsError


@dataclass
class Account:
    """Simulated trader account tracking cash balance, holdings, and locked collateral."""
    account_id: str
    cash_balance: float = 100_000.0
    locked_cash: float = 0.0
    holdings: Dict[str, int] = field(default_factory=dict)
    locked_holdings: Dict[str, int] = field(default_factory=dict)

    def __post_init__(self):
        self.account_id = self.account_id.strip()
        self.cash_balance = round(float(self.cash_balance), 4)
        self.locked_cash = round(float(self.locked_cash), 4)

    @property
    def available_cash(self) -> float:
        """Cash available for placing new buy orders."""
        return round(self.cash_balance - self.locked_cash, 4)

    def available_holding(self, symbol: str) -> int:
        """Shares available for placing new sell orders."""
        sym = symbol.upper().strip()
        total = self.holdings.get(sym, 0)
        locked = self.locked_holdings.get(sym, 0)
        return max(0, total - locked)

    def lock_cash(self, amount: float) -> None:
        """Lock cash collateral when a BUY order is submitted."""
        amt = round(amount, 4)
        if amt <= 0:
            return
        if amt > self.available_cash:
            raise InsufficientFundsError(
                f"Account '{self.account_id}' has insufficient cash: "
                f"available ₹{self.available_cash:,.2f}, required ₹{amt:,.2f}."
            )
        self.locked_cash = round(self.locked_cash + amt, 4)

    def unlock_cash(self, amount: float) -> None:
        """Release locked cash collateral (e.g. upon order cancellation)."""
        amt = round(amount, 4)
        self.locked_cash = max(0.0, round(self.locked_cash - amt, 4))

    def lock_holding(self, symbol: str, quantity: int) -> None:
        """Lock share collateral when a SELL order is submitted."""
        if quantity <= 0:
            return
        sym = symbol.upper().strip()
        avail = self.available_holding(sym)
        if quantity > avail:
            raise InsufficientHoldingsError(
                f"Account '{self.account_id}' has insufficient {sym} shares: "
                f"available {avail}, required {quantity}."
            )
        self.locked_holdings[sym] = self.locked_holdings.get(sym, 0) + quantity

    def unlock_holding(self, symbol: str, quantity: int) -> None:
        """Release locked share collateral (e.g. upon order cancellation)."""
        if quantity <= 0:
            return
        sym = symbol.upper().strip()
        current = self.locked_holdings.get(sym, 0)
        self.locked_holdings[sym] = max(0, current - quantity)

    def execute_buy(self, symbol: str, quantity: int, execution_price: float, reserved_price: float) -> None:
        """Settle executed BUY trade: pay execution cost, refund price improvement, receive shares."""
        sym = symbol.upper().strip()
        actual_cost = round(quantity * execution_price, 4)
        reserved_amt = round(quantity * reserved_price, 4)

        # Deduct actual cost from balance
        self.cash_balance = round(self.cash_balance - actual_cost, 4)
        # Unlock the reserved amount
        self.unlock_cash(reserved_amt)
        # Add purchased shares
        self.holdings[sym] = self.holdings.get(sym, 0) + quantity

    def execute_sell(self, symbol: str, quantity: int, execution_price: float) -> None:
        """Settle executed SELL trade: receive proceeds, deduct shares and locked collateral."""
        sym = symbol.upper().strip()
        proceeds = round(quantity * execution_price, 4)

        # Credit sale proceeds
        self.cash_balance = round(self.cash_balance + proceeds, 4)
        # Unlock and deduct sold shares
        self.unlock_holding(sym, quantity)
        self.holdings[sym] = max(0, self.holdings.get(sym, 0) - quantity)

    def deposit_cash(self, amount: float) -> None:
        """Deposit simulated cash into account."""
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.cash_balance = round(self.cash_balance + amount, 4)

    def deposit_shares(self, symbol: str, quantity: int) -> None:
        """Deposit simulated shares into account."""
        if quantity <= 0:
            raise ValueError("Share deposit quantity must be positive.")
        sym = symbol.upper().strip()
        self.holdings[sym] = self.holdings.get(sym, 0) + quantity

    def to_dict(self) -> dict:
        """Serialize account summary."""
        return {
            "account_id": self.account_id,
            "cash_balance": self.cash_balance,
            "locked_cash": self.locked_cash,
            "available_cash": self.available_cash,
            "holdings": dict(self.holdings),
            "locked_holdings": dict(self.locked_holdings),
        }
