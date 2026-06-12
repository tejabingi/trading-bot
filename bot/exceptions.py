"""Custom exceptions for the trading bot."""


class TradingBotError(Exception):
    """Base exception for all trading bot errors."""


class ValidationError(TradingBotError):
    """Raised when user input fails validation."""


class BinanceAPIError(TradingBotError):
    """Raised when the Binance API returns an error response."""

    def __init__(self, message: str, code: int | None = None):
        self.code = code
        super().__init__(message)


class NetworkError(TradingBotError):
    """Raised when a network request fails."""
