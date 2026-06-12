"""CLI entry point for the Binance Futures Testnet trading bot."""

import os
from pathlib import Path

import typer
from dotenv import load_dotenv

from bot.client import BinanceFuturesClient, DEFAULT_BASE_URL
from bot.exceptions import TradingBotError, ValidationError
from bot.logging_config import setup_logging
from bot.orders import OrderService

app = typer.Typer(
    name="trading-bot",
    help="Place MARKET and LIMIT orders on Binance Futures Testnet (USDT-M).",
    add_completion=False,
)


def _load_credentials() -> tuple[str, str]:
    load_dotenv()
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        typer.secho(
            "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET in .env",
            fg=typer.colors.RED,
            err=True,
        )
        raise typer.Exit(code=1)

    return api_key, api_secret


def _print_result(result: dict) -> None:
    if result.get("summary"):
        typer.echo("")
        typer.echo(result["summary"])
    if result.get("details"):
        typer.echo("")
        typer.echo(result["details"])
    typer.echo("")
    if result["success"]:
        typer.secho(result["message"], fg=typer.colors.GREEN)
    else:
        typer.secho(result["message"], fg=typer.colors.RED, err=True)


@app.command("place-order")
def place_order(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Trading pair, e.g. BTCUSDT"),
    side: str = typer.Option(..., "--side", help="Order side: BUY or SELL"),
    order_type: str = typer.Option(..., "--type", "-t", help="Order type: MARKET or LIMIT"),
    quantity: str = typer.Option(..., "--quantity", "-q", help="Order quantity"),
    price: str | None = typer.Option(None, "--price", "-p", help="Limit price (required for LIMIT)"),
    log_file: Path = typer.Option(Path("logs/trading_bot.log"), "--log-file", help="Log file path"),
) -> None:
    """Place a single order on Binance Futures Testnet."""
    logger = setup_logging(log_file)
    api_key, api_secret = _load_credentials()

    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret, logger=logger)
    service = OrderService(client, logger=logger)

    try:
        result = service.place_order(symbol, side, order_type, quantity, price)
    except (ValidationError, TradingBotError) as exc:
        result = service.handle_order_error(exc)
        _print_result(result)
        raise typer.Exit(code=1) from exc
    except Exception as exc:
        result = service.handle_order_error(exc)
        _print_result(result)
        raise typer.Exit(code=1) from exc

    _print_result(result)
    if not result["success"]:
        raise typer.Exit(code=1)


@app.command("interactive")
def interactive(
    log_file: Path = typer.Option(Path("logs/trading_bot.log"), "--log-file", help="Log file path"),
) -> None:
    """Interactive menu for placing orders with guided prompts."""
    logger = setup_logging(log_file)
    api_key, api_secret = _load_credentials()

    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret, logger=logger)
    service = OrderService(client, logger=logger)

    typer.secho("\n=== Binance Futures Testnet Trading Bot ===\n", fg=typer.colors.CYAN, bold=True)

    while True:
        typer.echo("1. Place order")
        typer.echo("2. Check connectivity")
        typer.echo("3. Exit")
        choice = typer.prompt("Select an option", default="1")

        if choice == "3":
            typer.echo("Goodbye!")
            break

        if choice == "2":
            try:
                client.ping()
                typer.secho("Connected to Binance Futures Testnet.", fg=typer.colors.GREEN)
            except TradingBotError as exc:
                typer.secho(f"Connection failed: {exc}", fg=typer.colors.RED)
            typer.echo("")
            continue

        symbol = typer.prompt("Symbol (e.g. BTCUSDT)", default="BTCUSDT")
        side = typer.prompt("Side (BUY/SELL)", default="BUY")
        order_type = typer.prompt("Order type (MARKET/LIMIT)", default="MARKET")
        quantity = typer.prompt("Quantity", default="0.001")

        price = None
        if order_type.strip().upper() == "LIMIT":
            price = typer.prompt("Limit price")

        try:
            result = service.place_order(symbol, side, order_type, quantity, price)
        except (ValidationError, TradingBotError) as exc:
            result = service.handle_order_error(exc)
        except Exception as exc:
            result = service.handle_order_error(exc)

        _print_result(result)
        typer.echo("")


@app.command("ping")
def ping(
    log_file: Path = typer.Option(Path("logs/trading_bot.log"), "--log-file", help="Log file path"),
) -> None:
    """Verify connectivity to Binance Futures Testnet."""
    logger = setup_logging(log_file)
    api_key, api_secret = _load_credentials()
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret, logger=logger)

    try:
        client.ping()
        typer.secho(f"Successfully connected to {DEFAULT_BASE_URL}", fg=typer.colors.GREEN)
    except TradingBotError as exc:
        typer.secho(f"Connection failed: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc


def main() -> None:
    app()


if __name__ == "__main__":
    main()
