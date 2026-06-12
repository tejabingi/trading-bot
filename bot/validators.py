"""Input validation for order parameters."""

from decimal import Decimal, InvalidOperation

from bot.exceptions import ValidationError

VALID_SIDES = frozenset({"BUY", "SELL"})
VALID_ORDER_TYPES = frozenset({"MARKET", "LIMIT"})


def validate_symbol(symbol: str) -> str:
    """Validate and normalize a trading pair symbol."""
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol is required (e.g., BTCUSDT).")

    normalized = symbol.strip().upper()
    if not normalized.isalnum() or len(normalized) < 5:
        raise ValidationError(f"Invalid symbol format: '{symbol}'. Expected format like BTCUSDT.")

    return normalized


def validate_side(side: str) -> str:
    """Validate order side."""
    if not side or not side.strip():
        raise ValidationError("Side is required (BUY or SELL).")

    normalized = side.strip().upper()
    if normalized not in VALID_SIDES:
        raise ValidationError(f"Invalid side: '{side}'. Must be BUY or SELL.")

    return normalized


def validate_order_type(order_type: str) -> str:
    """Validate order type."""
    if not order_type or not order_type.strip():
        raise ValidationError("Order type is required (MARKET or LIMIT).")

    normalized = order_type.strip().upper()
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError(f"Invalid order type: '{order_type}'. Must be MARKET or LIMIT.")

    return normalized


def validate_quantity(quantity: str) -> str:
    """Validate order quantity."""
    if quantity is None or not str(quantity).strip():
        raise ValidationError("Quantity is required and must be a positive number.")

    try:
        value = Decimal(str(quantity).strip())
    except InvalidOperation as exc:
        raise ValidationError(f"Invalid quantity: '{quantity}'. Must be a numeric value.") from exc

    if value <= 0:
        raise ValidationError(f"Quantity must be positive, got: {quantity}.")

    return format(value.normalize(), "f")


def validate_price(price: str | None, order_type: str) -> str | None:
    """Validate limit price when required."""
    if order_type == "MARKET":
        return None

    if price is None or not str(price).strip():
        raise ValidationError("Price is required for LIMIT orders.")

    try:
        value = Decimal(str(price).strip())
    except InvalidOperation as exc:
        raise ValidationError(f"Invalid price: '{price}'. Must be a numeric value.") from exc

    if value <= 0:
        raise ValidationError(f"Price must be positive, got: {price}.")

    return format(value.normalize(), "f")


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> dict[str, str | None]:
    """Validate all order parameters and return normalized values."""
    normalized_type = validate_order_type(order_type)

    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "type": normalized_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, normalized_type),
    }
