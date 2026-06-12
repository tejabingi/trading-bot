"""Order placement logic and response formatting."""

import logging
from typing import Any

from bot.client import BinanceFuturesClient
from bot.exceptions import TradingBotError, ValidationError
from bot.validators import validate_order_params


def format_order_summary(params: dict[str, str]) -> str:
    """Build a human-readable order request summary."""
    lines = [
        "Order Request Summary",
        "-" * 40,
        f"  Symbol   : {params['symbol']}",
        f"  Side     : {params['side']}",
        f"  Type     : {params['type']}",
        f"  Quantity : {params['quantity']}",
    ]
    if params.get("price"):
        lines.append(f"  Price    : {params['price']}")
    return "\n".join(lines)


def format_order_response(response: dict[str, Any]) -> str:
    """Build a human-readable order response summary."""
    avg_price = response.get("avgPrice", "0")
    if avg_price in ("0", "0.00000", "", None):
        avg_price_display = "N/A (not yet filled)"
    else:
        avg_price_display = avg_price

    lines = [
        "Order Response Details",
        "-" * 40,
        f"  Order ID     : {response.get('orderId', 'N/A')}",
        f"  Status       : {response.get('status', 'N/A')}",
        f"  Executed Qty : {response.get('executedQty', 'N/A')}",
        f"  Avg Price    : {avg_price_display}",
        f"  Symbol       : {response.get('symbol', 'N/A')}",
        f"  Side         : {response.get('side', 'N/A')}",
        f"  Type         : {response.get('type', 'N/A')}",
    ]
    if response.get("price"):
        lines.append(f"  Price        : {response['price']}")
    return "\n".join(lines)


class OrderService:
    """High-level service for placing and managing orders."""

    def __init__(self, client: BinanceFuturesClient, logger: logging.Logger | None = None):
        self.client = client
        self.logger = logger or logging.getLogger("trading_bot.orders")

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
    ) -> dict[str, Any]:
        """Validate input, place an order, and return the API response."""
        try:
            params = validate_order_params(symbol, side, order_type, quantity, price)
        except ValidationError:
            self.logger.error(
                "Validation failed | symbol=%s side=%s type=%s qty=%s price=%s",
                symbol,
                side,
                order_type,
                quantity,
                price,
            )
            raise

        self.logger.info("Placing order | %s", params)

        response = self.client.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["type"],
            quantity=params["quantity"],
            price=params["price"],
        )

        self.logger.info(
            "Order placed successfully | orderId=%s status=%s executedQty=%s avgPrice=%s",
            response.get("orderId"),
            response.get("status"),
            response.get("executedQty"),
            response.get("avgPrice"),
        )

        return {
            "params": params,
            "response": response,
            "summary": format_order_summary(params),
            "details": format_order_response(response),
            "success": True,
            "message": f"Order placed successfully (orderId: {response.get('orderId')}).",
        }

    def handle_order_error(self, exc: Exception) -> dict[str, Any]:
        """Convert exceptions into a structured failure result."""
        if isinstance(exc, ValidationError):
            message = f"Validation error: {exc}"
        elif isinstance(exc, TradingBotError):
            message = str(exc)
        else:
            message = f"Unexpected error: {exc}"

        self.logger.error("Order failed | %s", message, exc_info=not isinstance(exc, (ValidationError, TradingBotError)))

        return {
            "params": None,
            "response": None,
            "summary": "",
            "details": "",
            "success": False,
            "message": message,
        }
