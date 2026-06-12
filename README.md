# Binance Futures Testnet Trading Bot

A small Python CLI application that places **MARKET** and **LIMIT** orders on [Binance Futures Testnet (USDT-M)](https://testnet.binancefuture.com/) with structured logging, input validation, and clear error handling.

## Features

- Place **MARKET** and **LIMIT** orders (BUY / SELL)
- CLI via [Typer](https://typer.tiangolo.com/) with direct flags or interactive menu
- Separated layers: API client, order service, validators, CLI
- File logging of API requests, responses, and errors
- Handles invalid input, API errors, and network failures

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   ├── logging_config.py  # Logging setup
│   └── exceptions.py      # Custom exceptions
├── cli.py                 # CLI entry point
├── logs/                  # Log output (sample logs included)
├── requirements.txt
├── .env.example
└── README.md
```

## Prerequisites

- Python 3.10+
- A [Binance Futures Testnet](https://testnet.binancefuture.com/) account with API key and secret

## Setup

1. **Clone the repository**

   ```bash
   git clone <your-repo-url>
   cd trading_bot
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API credentials**

   Copy `.env.example` to `.env` and add your testnet credentials:

   ```bash
   copy .env.example .env   # Windows
   cp .env.example .env     # macOS / Linux
   ```

   Edit `.env`:

   ```
   BINANCE_API_KEY=your_testnet_api_key
   BINANCE_API_SECRET=your_testnet_api_secret
   ```

5. **Verify connectivity**

   ```bash
   python cli.py ping
   ```

## How to Run

### Direct command (recommended for scripting)

**MARKET order (BUY):**

```bash
python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**LIMIT order (SELL):**

```bash
python cli.py place-order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000
```

### Interactive menu (bonus UX)

```bash
python cli.py interactive
```

This launches a guided menu where you can place orders step-by-step or check connectivity.

### CLI options

| Option | Short | Description |
|--------|-------|-------------|
| `--symbol` | `-s` | Trading pair (e.g. `BTCUSDT`) |
| `--side` | | `BUY` or `SELL` |
| `--type` | `-t` | `MARKET` or `LIMIT` |
| `--quantity` | `-q` | Order quantity |
| `--price` | `-p` | Limit price (required for LIMIT) |
| `--log-file` | | Log file path (default: `logs/trading_bot.log`) |

## Example Output

```
Order Request Summary
----------------------------------------
  Symbol   : BTCUSDT
  Side     : BUY
  Type     : MARKET
  Quantity : 0.001

Order Response Details
----------------------------------------
  Order ID     : 123456789
  Status       : FILLED
  Executed Qty : 0.001
  Avg Price    : 97234.50
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET

Order placed successfully (orderId: 123456789).
```

## Logging

All API requests, responses, and errors are written to `logs/trading_bot.log` (or a custom path via `--log-file`).

Sample log files are included in `logs/`:

- `sample_market_order.log` — example MARKET order flow
- `sample_limit_order.log` — example LIMIT order flow

Run the commands above with your credentials to generate live logs.

## Assumptions

- **One-way position mode** (default on testnet); no hedge-mode `positionSide` parameter is sent.
- **USDT-M perpetual futures** only; base URL is `https://testnet.binancefuture.com`.
- **LIMIT orders** use `timeInForce=GTC` (Good Till Cancel).
- **Credentials** are loaded from environment variables via `.env` (not passed on the command line).
- Minimum order size and price precision depend on the symbol; use values allowed by testnet (e.g. `0.001` BTC for BTCUSDT).
- Testnet funds are virtual; no real money is involved.

## Error Handling

| Scenario | Behavior |
|----------|----------|
| Invalid symbol, side, type, quantity, or price | Validation error with clear message, exit code 1 |
| Missing price on LIMIT order | Validation error before API call |
| Binance API rejection (e.g. insufficient margin) | API error logged and displayed |
| Network timeout / connection failure | Network error logged and displayed |
| Missing API credentials | Error message pointing to `.env` setup |

## API Reference

This bot uses the Binance Futures REST API:

- Base URL: `https://testnet.binancefuture.com`
- Endpoint: `POST /fapi/v1/order`

Documentation: [Binance Futures API](https://binance-docs.github.io/apidocs/futures/en/)

## License

MIT
