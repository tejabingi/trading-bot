"""Binance Futures Testnet API client."""

import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import httpx

from bot.exceptions import BinanceAPIError, NetworkError

DEFAULT_BASE_URL = "https://testnet.binancefuture.com"
REQUEST_TIMEOUT = 30.0


class BinanceFuturesClient:
    """Wrapper for Binance USDT-M Futures Testnet REST API."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = DEFAULT_BASE_URL,
        logger: logging.Logger | None = None,
    ):
        if not api_key or not api_secret:
            raise ValueError("API key and secret are required.")

        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.logger = logger or logging.getLogger("trading_bot.client")

    def _sign(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        params = dict(params or {})

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        headers = {"X-MBX-APIKEY": self.api_key}

        self.logger.info("API request | %s %s | params=%s", method, endpoint, self._sanitize_params(params))

        try:
            with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
                response = client.request(method, url, params=params, headers=headers)
        except httpx.TimeoutException as exc:
            self.logger.error("Network timeout | %s %s", method, endpoint)
            raise NetworkError("Request timed out. Check your network connection.") from exc
        except httpx.RequestError as exc:
            self.logger.error("Network error | %s %s | %s", method, endpoint, exc)
            raise NetworkError(f"Network request failed: {exc}") from exc

        self.logger.info(
            "API response | %s %s | status=%s | body=%s",
            method,
            endpoint,
            response.status_code,
            response.text,
        )

        if not response.text.strip():
            data: dict[str, Any] = {}
        else:
            try:
                data = response.json()
            except ValueError as exc:
                self.logger.error("Invalid JSON response | %s", response.text)
                raise BinanceAPIError("Invalid response from Binance API.") from exc

        if response.status_code >= 400 or (
            isinstance(data, dict) and "code" in data and "msg" in data
        ):
            code = data.get("code")
            msg = data.get("msg", "Unknown API error")
            self.logger.error("API error | code=%s | msg=%s", code, msg)
            raise BinanceAPIError(f"Binance API error ({code}): {msg}", code=code)

        return data

    @staticmethod
    def _sanitize_params(params: dict[str, Any]) -> dict[str, Any]:
        sanitized = dict(params)
        if "signature" in sanitized:
            sanitized["signature"] = "***"
        return sanitized

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        time_in_force: str = "GTC",
    ) -> dict[str, Any]:
        """Place a new futures order."""
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            if price is None:
                raise ValueError("Price is required for LIMIT orders.")
            params["price"] = price
            params["timeInForce"] = time_in_force

        return self._request("POST", "/fapi/v1/order", params=params, signed=True)

    def get_exchange_info(self, symbol: str | None = None) -> dict[str, Any]:
        """Fetch exchange information, optionally filtered by symbol."""
        params = {"symbol": symbol} if symbol else None
        return self._request("GET", "/fapi/v1/exchangeInfo", params=params)

    def get_account_balance(self) -> list[dict[str, Any]]:
        """Fetch futures account balance."""
        data = self._request("GET", "/fapi/v2/balance", signed=True)
        return data

    def ping(self) -> bool:
        """Check connectivity to the testnet API."""
        self._request("GET", "/fapi/v1/ping")
        return True
