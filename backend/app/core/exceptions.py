"""Custom application exceptions for domain validation and business errors."""


class ChronosMatchException(Exception):
    """Base exception for all ChronosMatch application errors."""
    def __init__(self, message: str, code: str = "GENERIC_ERROR"):
        super().__init__(message)
        self.message = message
        self.code = code


class OrderValidationError(ChronosMatchException):
    """Raised when an order fails business or input validation rules."""
    def __init__(self, message: str):
        super().__init__(message, code="ORDER_VALIDATION_ERROR")


class InvalidOrderStateError(ChronosMatchException):
    """Raised when an illegal order status transition is attempted."""
    def __init__(self, message: str):
        super().__init__(message, code="INVALID_ORDER_STATE")


class OrderNotFoundError(ChronosMatchException):
    """Raised when a referenced order ID cannot be located."""
    def __init__(self, order_id: str):
        super().__init__(f"Order '{order_id}' was not found.", code="ORDER_NOT_FOUND")


class InsufficientFundsError(ChronosMatchException):
    """Raised when an account lacks cash balance to execute a BUY order."""
    def __init__(self, message: str):
        super().__init__(message, code="INSUFFICIENT_FUNDS")


class InsufficientHoldingsError(ChronosMatchException):
    """Raised when an account lacks asset shares to execute a SELL order."""
    def __init__(self, message: str):
        super().__init__(message, code="INSUFFICIENT_HOLDINGS")
