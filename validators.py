"""
Input validation for trading parameters.

Validates symbols, sides, order types, quantities, and prices
before they reach the API layer.
"""

import re
from typing import Optional


# Supported order types
VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_LIMIT")

# Symbol pattern: uppercase letters only, 4-20 chars (e.g., BTCUSDT, ETHUSDT)
SYMBOL_PATTERN = re.compile(r"^[A-Z]{4,20}$")


class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalize the trading symbol.

    Args:
        symbol: Trading pair symbol (e.g., 'btcusdt' or 'BTCUSDT').

    Returns:
        Uppercased, validated symbol string.

    Raises:
        ValidationError: If symbol format is invalid.
    """
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. "
            "Must be 4-20 uppercase letters (e.g., BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Args:
        side: Order side ('BUY' or 'SELL').

    Returns:
        Uppercased, validated side string.

    Raises:
        ValidationError: If side is not BUY or SELL.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Args:
        order_type: Type of order ('MARKET', 'LIMIT', or 'STOP_LIMIT').

    Returns:
        Uppercased, validated order type string.

    Raises:
        ValidationError: If order type is not supported.
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """
    Validate the order quantity.

    Args:
        quantity: Amount to trade.

    Returns:
        Validated quantity as float.

    Raises:
        ValidationError: If quantity is not positive.
    """
    if quantity <= 0:
        raise ValidationError(
            f"Invalid quantity '{quantity}'. Must be a positive number."
        )
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the price parameter based on order type.

    Args:
        price: Limit price (required for LIMIT and STOP_LIMIT orders).
        order_type: The validated order type.

    Returns:
        Validated price or None for MARKET orders.

    Raises:
        ValidationError: If price is missing for LIMIT/STOP_LIMIT or invalid.
    """
    if order_type in ("LIMIT", "STOP_LIMIT"):
        if price is None or price <= 0:
            raise ValidationError(
                f"Price is required and must be positive for {order_type} orders."
            )
        return price
    return None


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the stop price for STOP_LIMIT orders.

    Args:
        stop_price: Trigger price for stop-limit orders.
        order_type: The validated order type.

    Returns:
        Validated stop price or None for non-stop orders.

    Raises:
        ValidationError: If stop price is missing for STOP_LIMIT orders.
    """
    if order_type == "STOP_LIMIT":
        if stop_price is None or stop_price <= 0:
            raise ValidationError(
                "Stop price is required and must be positive for STOP_LIMIT orders."
            )
        return stop_price
    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> dict:
    """
    Run all validations and return a clean parameter dict.

    Args:
        symbol: Trading pair symbol.
        side: BUY or SELL.
        order_type: MARKET, LIMIT, or STOP_LIMIT.
        quantity: Order quantity.
        price: Limit price (optional for MARKET).
        stop_price: Stop trigger price (optional, for STOP_LIMIT).

    Returns:
        Dictionary of validated parameters.

    Raises:
        ValidationError: On any validation failure.
    """
    validated_type = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, validated_type),
        "stop_price": validate_stop_price(stop_price, validated_type),
    }
