"""
Binance Futures Testnet API Client.

Handles authentication (HMAC-SHA256 signing), request construction,
and low-level communication with the Binance Futures Testnet REST API.
"""

import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

logger = logging.getLogger("primetrade.client")

# Binance Futures Testnet base URL
BASE_URL = "https://testnet.binancefuture.com"

# Timeout for HTTP requests (seconds)
REQUEST_TIMEOUT = 15


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, status_code: int, code: int, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{code}]: {message} (HTTP {status_code})")


class BinanceClient:
    """
    Low-level client for the Binance Futures Testnet API.

    Handles request signing, header construction, and response parsing.
    """

    def __init__(self, api_key: str, api_secret: str):
        """
        Initialize the Binance client.

        Args:
            api_key: Binance Futures Testnet API key.
            api_secret: Binance Futures Testnet API secret.
        """
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")

        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = BASE_URL

        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.info("BinanceClient initialized for testnet: %s", self.base_url)

    def _generate_signature(self, query_string: str) -> str:
        """
        Generate HMAC-SHA256 signature for the query string.

        Args:
            query_string: URL-encoded parameter string.

        Returns:
            Hex-encoded signature.
        """
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _get_timestamp(self) -> int:
        """Return current timestamp in milliseconds."""
        return int(time.time() * 1000)

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = True,
    ) -> Dict[str, Any]:
        """
        Send a signed request to the Binance API.

        Args:
            method: HTTP method ('GET', 'POST', 'DELETE').
            endpoint: API endpoint path (e.g., '/fapi/v1/order').
            params: Query parameters.
            signed: Whether the request requires HMAC signing.

        Returns:
            Parsed JSON response as a dictionary.

        Raises:
            BinanceAPIError: On API-level errors (4xx/5xx with error body).
            requests.RequestException: On network-level errors.
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        if signed:
            params["timestamp"] = self._get_timestamp()
            query_string = urlencode(params)
            params["signature"] = self._generate_signature(query_string)

        logger.debug(
            "API Request: %s %s | params=%s",
            method, endpoint,
            {k: v for k, v in params.items() if k != "signature"},
        )

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                timeout=REQUEST_TIMEOUT,
            )
        except requests.ConnectionError as e:
            logger.error("Network connection error: %s", e)
            raise
        except requests.Timeout as e:
            logger.error("Request timed out after %ds: %s", REQUEST_TIMEOUT, e)
            raise
        except requests.RequestException as e:
            logger.error("Unexpected request error: %s", e)
            raise

        logger.debug(
            "API Response: HTTP %d | body=%s",
            response.status_code, response.text[:500],
        )

        # Parse response
        try:
            data = response.json()
        except ValueError:
            logger.error("Failed to parse JSON response: %s", response.text[:500])
            raise BinanceAPIError(response.status_code, -1, "Invalid JSON response")

        # Handle API errors
        if response.status_code >= 400:
            error_code = data.get("code", -1)
            error_msg = data.get("msg", "Unknown error")
            logger.error(
                "API error: HTTP %d | code=%d | msg=%s",
                response.status_code, error_code, error_msg,
            )
            raise BinanceAPIError(response.status_code, error_code, error_msg)

        return data

    # --- Public API methods ---

    def get_server_time(self) -> Dict[str, Any]:
        """Fetch the server time (useful for connectivity check)."""
        return self._request("GET", "/fapi/v1/time", signed=False)

    def get_exchange_info(self) -> Dict[str, Any]:
        """Fetch exchange trading rules and symbol information."""
        return self._request("GET", "/fapi/v1/exchangeInfo", signed=False)

    def get_ticker_price(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch the latest price for a symbol.

        Args:
            symbol: Trading pair (e.g., 'BTCUSDT').

        Returns:
            Dict with 'symbol' and 'price' keys.
        """
        return self._request(
            "GET", "/fapi/v1/ticker/price",
            params={"symbol": symbol},
            signed=False,
        )

    def get_account_info(self) -> Dict[str, Any]:
        """Fetch account information including balances."""
        return self._request("GET", "/fapi/v2/account")

    def place_order(self, **params) -> Dict[str, Any]:
        """
        Place a new order on Binance Futures.

        Args:
            **params: Order parameters (symbol, side, type, quantity, etc.).

        Returns:
            Order response from Binance API.
        """
        logger.info("Placing order: %s", params)
        response = self._request("POST", "/fapi/v1/order", params=params)
        logger.info(
            "Order placed successfully: orderId=%s, status=%s",
            response.get("orderId"), response.get("status"),
        )
        return response

    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Query an existing order.

        Args:
            symbol: Trading pair.
            order_id: The order ID to query.

        Returns:
            Order details from Binance API.
        """
        return self._request(
            "GET", "/fapi/v1/order",
            params={"symbol": symbol, "orderId": order_id},
        )

    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an open order.

        Args:
            symbol: Trading pair.
            order_id: The order ID to cancel.

        Returns:
            Cancellation response from Binance API.
        """
        logger.info("Cancelling order: symbol=%s, orderId=%d", symbol, order_id)
        return self._request(
            "DELETE", "/fapi/v1/order",
            params={"symbol": symbol, "orderId": order_id},
        )

    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """
        Get all open orders, optionally filtered by symbol.

        Args:
            symbol: Optional trading pair filter.

        Returns:
            List of open orders.
        """
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._request("GET", "/fapi/v1/openOrders", params=params)
