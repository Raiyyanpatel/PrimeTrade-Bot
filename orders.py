"""
Order placement logic for PrimeTrade Bot.

High-level order functions that combine validation, API calls,
and structured output formatting.
"""

import logging
from typing import Any, Dict, Optional

from bot.client import BinanceClient, BinanceAPIError
from bot.validators import validate_all, ValidationError

logger = logging.getLogger("primetrade.orders")


def _format_order_request(params: dict) -> str:
    """Format order parameters as a human-readable summary."""
    lines = [
        "+---------------------------------------------+",
        "|            ORDER REQUEST SUMMARY             |",
        "+---------------------------------------------+",
        f"|  Symbol     : {params['symbol']:<30}|",
        f"|  Side       : {params['side']:<30}|",
        f"|  Type       : {params['order_type']:<30}|",
        f"|  Quantity   : {str(params['quantity']):<30}|",
    ]
    if params.get("price"):
        lines.append(f"|  Price      : {str(params['price']):<30}|")
    if params.get("stop_price"):
        lines.append(f"|  Stop Price : {str(params['stop_price']):<30}|")
    lines.append("+---------------------------------------------+")
    return "\n".join(lines)


def _is_nonzero(value) -> bool:
    """Check if a value is meaningful (not zero, not '0', not '0.00', etc)."""
    if value is None or value == "N/A":
        return False
    try:
        return float(value) != 0.0
    except (ValueError, TypeError):
        return bool(value)


def _format_order_response(response: dict) -> str:
    """Format order response as a human-readable summary."""
    status = response.get("status", "N/A")
    order_id = response.get("orderId", "N/A")
    executed_qty = response.get("executedQty", "N/A")
    avg_price = response.get("avgPrice", "N/A")
    orig_qty = response.get("origQty", "N/A")
    order_type = response.get("type", "N/A")
    side = response.get("side", "N/A")
    symbol = response.get("symbol", "N/A")
    cum_quote = response.get("cumQuote", response.get("cumQty", "N/A"))

    lines = [
        "+---------------------------------------------+",
        "|           ORDER RESPONSE DETAILS             |",
        "+---------------------------------------------+",
        f"|  Order ID   : {str(order_id):<30}|",
        f"|  Symbol     : {symbol:<30}|",
        f"|  Side       : {side:<30}|",
        f"|  Type       : {order_type:<30}|",
        f"|  Status     : {status:<30}|",
        f"|  Orig Qty   : {str(orig_qty):<30}|",
    ]

    # Only show execution details if there are fills
    if _is_nonzero(executed_qty):
        lines.append(f"|  Exec Qty   : {str(executed_qty):<30}|")
    if _is_nonzero(avg_price):
        lines.append(f"|  Avg Price  : {str(avg_price):<30}|")
    if _is_nonzero(cum_quote):
        lines.append(f"|  Total Cost : {str(cum_quote):<30}|")

    # Only show price fields when relevant
    price_val = response.get("price", "0")
    stop_val = response.get("stopPrice", "0")
    if _is_nonzero(price_val):
        lines.append(f"|  Price      : {str(price_val):<30}|")
    if _is_nonzero(stop_val):
        lines.append(f"|  Stop Price : {str(stop_val):<30}|")
    if response.get("timeInForce"):
        lines.append(f"|  TIF        : {response['timeInForce']:<30}|")

    lines.append("+---------------------------------------------+")
    return "\n".join(lines)


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """
    Validate inputs and place an order on Binance Futures Testnet.

    Args:
        client: Initialized BinanceClient instance.
        symbol: Trading pair (e.g., 'BTCUSDT').
        side: Order side ('BUY' or 'SELL').
        order_type: Order type ('MARKET', 'LIMIT', or 'STOP_LIMIT').
        quantity: Order quantity.
        price: Limit price (required for LIMIT and STOP_LIMIT).
        stop_price: Stop trigger price (required for STOP_LIMIT).
        time_in_force: Time in force for limit orders (default: 'GTC').

    Returns:
        Order response dictionary from the Binance API.

    Raises:
        ValidationError: If input parameters fail validation.
        BinanceAPIError: If the API returns an error.
    """
    # Step 1: Validate all inputs
    validated = validate_all(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )

    # Print & log request summary
    request_summary = _format_order_request(validated)
    print(f"\n{request_summary}\n")
    logger.info("Order request: %s", validated)

    # Step 2: Build API parameters
    api_params = {
        "symbol": validated["symbol"],
        "side": validated["side"],
        "type": validated["order_type"] if validated["order_type"] != "STOP_LIMIT" else "STOP",
        "quantity": validated["quantity"],
        "newOrderRespType": "RESULT",  # Get fill details instead of just ACK
    }

    # Add price for LIMIT orders
    if validated["order_type"] == "LIMIT":
        api_params["price"] = validated["price"]
        api_params["timeInForce"] = time_in_force

    # Add price and stopPrice for STOP_LIMIT orders
    if validated["order_type"] == "STOP_LIMIT":
        api_params["price"] = validated["price"]
        api_params["stopPrice"] = validated["stop_price"]
        api_params["timeInForce"] = time_in_force

    # Step 3: Place the order
    response = client.place_order(**api_params)

    # Step 4: Print & log response
    response_summary = _format_order_response(response)
    print(f"\n{response_summary}\n")
    logger.info("Order response: %s", response)

    # Step 5: Print success message
    status = response.get("status", "UNKNOWN")
    order_id = response.get("orderId", "N/A")

    if status in ("FILLED", "NEW", "PARTIALLY_FILLED"):
        print(f"[SUCCESS] Order {order_id} placed successfully! Status: {status}")
        logger.info("Order %s completed with status: %s", order_id, status)
    else:
        print(f"[WARNING] Order {order_id} returned status: {status}")
        logger.warning("Order %s has unexpected status: %s", order_id, status)

    return response


def get_current_price(client: BinanceClient, symbol: str) -> str:
    """
    Fetch and display the current price for a symbol.

    Args:
        client: Initialized BinanceClient.
        symbol: Trading pair.

    Returns:
        Current price as a string.
    """
    ticker = client.get_ticker_price(symbol)
    price = ticker.get("price", "N/A")
    print(f"\n[PRICE] Current {symbol} price: {price}\n")
    logger.info("Fetched price for %s: %s", symbol, price)
    return price
