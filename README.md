# PrimeTrade Bot

A simplified Python trading bot for placing orders on the **Binance Futures Testnet (USDT-M)**. Built with direct REST API calls, structured logging, comprehensive input validation, and a polished CLI interface.

---

## What This Project Does

PrimeTrade Bot is a command-line application that connects to the Binance Futures Testnet and places trading orders. It supports three order types (Market, Limit, and Stop-Limit), handles both BUY and SELL sides, validates all inputs before sending them to the API, and logs every request and response to a rotating log file.

The application is built with a clean 3-layer architecture:

```
cli.py (CLI Layer)  -->  bot/orders.py (Logic Layer)  -->  bot/client.py (API Layer)
     |                        |                                  |
  Click CLI              Validation                   HMAC-SHA256 Signing
  User I/O               Formatting                   HTTP Requests
  Error Display           Business Rules               Response Parsing
```

- **CLI Layer** (`cli.py`): Handles user interaction using Click. Parses command-line arguments, displays formatted output, and catches all errors cleanly.
- **Logic Layer** (`bot/orders.py`): Validates inputs via `bot/validators.py`, constructs the correct API parameters for each order type, calls the API client, and formats the response into readable tables.
- **API Layer** (`bot/client.py`): Manages direct HTTP communication with the Binance Futures Testnet. Signs every authenticated request with HMAC-SHA256, handles timeouts, and parses error responses.

Supporting modules:
- **`bot/validators.py`**: Six dedicated validators for symbol, side, order type, quantity, price, and stop price. Raises `ValidationError` with clear messages on invalid input.
- **`bot/logging_config.py`**: Configures dual logging (console + rotating file). File logs include timestamps, module names, function names, and line numbers for debugging.

---

## Project Structure

```
primetrade/
|-- bot/
|   |-- __init__.py          # Package initializer
|   |-- client.py            # Binance REST API client with HMAC-SHA256 signing
|   |-- orders.py            # Order placement logic and output formatting
|   |-- validators.py        # Input validation for all trading parameters
|   |-- logging_config.py    # Rotating file logger + console logger setup
|-- logs/
|   |-- trading_bot.log          # Runtime log (auto-generated)
|   |-- sample_market_order.log  # Log from a real MARKET order execution
|   |-- sample_limit_order.log   # Log from a real LIMIT order execution
|-- cli.py                   # CLI entry point (Click-based, 4 commands)
|-- .env.example             # Example environment variable file
|-- .gitignore               # Python gitignore
|-- requirements.txt         # Dependencies
|-- README.md                # This file
```

---

## Setup

### Prerequisites

- Python 3.8 or higher
- A Binance Futures Testnet account with API credentials

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/primetrade.git
cd primetrade
```

### Step 2: Create a Virtual Environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

The project uses three dependencies:
- `requests` - HTTP library for API calls
- `click` - CLI framework for argument parsing and colored output
- `python-dotenv` - Loads API credentials from a `.env` file

### Step 4: Configure API Credentials

1. Go to https://testnet.binancefuture.com/ and log in
2. Navigate to API Management and generate a new API key
3. Copy `.env.example` to `.env` and add your credentials:

```bash
cp .env.example .env
```

Edit the `.env` file:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

Alternatively, set environment variables directly:

```bash
# Windows (Command Prompt)
set BINANCE_API_KEY=your_key
set BINANCE_API_SECRET=your_secret

# Windows (PowerShell)
$env:BINANCE_API_KEY="your_key"
$env:BINANCE_API_SECRET="your_secret"

# macOS/Linux
export BINANCE_API_KEY=your_key
export BINANCE_API_SECRET=your_secret
```

---

## How to Run

### View All Available Commands

```bash
python cli.py --help
```

Output:
```
Usage: cli.py [OPTIONS] COMMAND [ARGS]...

  PrimeTrade Bot -- Binance Futures Testnet Trading CLI

Options:
  --log-level [debug|info|warning|error]  Set the logging level.
  --help                                  Show this message and exit.

Commands:
  account      Display account information and balances.
  interactive  Launch interactive order placement mode.
  order        Place a new order on Binance Futures Testnet.
  price        Fetch the current price for a trading pair.
```

### Place a Market Order

Buys or sells immediately at the current market price.

```bash
python cli.py order -s BTCUSDT -S BUY -t MARKET -q 0.01
```

### Place a Limit Order

Places an order that executes when the market reaches your specified price.

```bash
python cli.py order -s ETHUSDT -S SELL -t LIMIT -q 0.1 -p 4000
```

### Place a Stop-Limit Order (Bonus Feature)

Places a limit order that activates only when the price hits a stop trigger level.

```bash
python cli.py order -s BTCUSDT -S BUY -t STOP_LIMIT -q 0.01 -p 65500 --stop-price 65000
```

### Check Current Price

```bash
python cli.py price -s BTCUSDT
```

### View Account Balances

```bash
python cli.py account
```

### Interactive Mode (Bonus Feature)

Step-by-step guided order placement with prompts:

```bash
python cli.py interactive
```

### Enable Debug Logging

```bash
python cli.py --log-level DEBUG order -s BTCUSDT -S BUY -t MARKET -q 0.01
```

---

## Example Output

### Market Buy Order

```
  +==========================================================+
  |   ____       _                 _____              _      |
  |  |  _ \ _ __(_)_ __ ___   ___|_   _| __ __ _  __| | ___ |
  |  |  __/| |  | | | | | | |  __/ | || | | (_| | (_| |  __/|
  |  |_|   |_|  |_|_| |_| |_|\___| |_||_|  \__,_|\__,_|\___|
  |            Binance Futures Testnet (USDT-M)              |
  |                    TRADE BOT v1.0                        |
  +==========================================================+

[PRICE] Current BTCUSDT price: 70126.90

+---------------------------------------------+
|            ORDER REQUEST SUMMARY             |
+---------------------------------------------+
|  Symbol     : BTCUSDT                       |
|  Side       : BUY                           |
|  Type       : MARKET                        |
|  Quantity   : 0.01                          |
+---------------------------------------------+

+---------------------------------------------+
|           ORDER RESPONSE DETAILS             |
+---------------------------------------------+
|  Order ID   : 12898741666                   |
|  Symbol     : BTCUSDT                       |
|  Side       : BUY                           |
|  Type       : MARKET                        |
|  Status     : NEW                           |
|  Orig Qty   : 0.010                         |
|  Exec Qty   : 0.000                         |
|  Avg Price  : 0.00                          |
+---------------------------------------------+

[SUCCESS] Order 12898741666 placed successfully! Status: NEW
```

### Limit Sell Order

```
[PRICE] Current ETHUSDT price: 2140.18

+---------------------------------------------+
|            ORDER REQUEST SUMMARY             |
+---------------------------------------------+
|  Symbol     : ETHUSDT                       |
|  Side       : SELL                          |
|  Type       : LIMIT                         |
|  Quantity   : 0.1                           |
|  Price      : 4000.0                        |
+---------------------------------------------+

+---------------------------------------------+
|           ORDER RESPONSE DETAILS             |
+---------------------------------------------+
|  Order ID   : 8581922789                    |
|  Symbol     : ETHUSDT                       |
|  Side       : SELL                          |
|  Type       : LIMIT                         |
|  Status     : NEW                           |
|  Orig Qty   : 0.100                         |
|  Exec Qty   : 0.000                         |
|  Avg Price  : 0.00                          |
|  Price      : 4000.00                       |
|  TIF        : GTC                           |
+---------------------------------------------+

[SUCCESS] Order 8581922789 placed successfully! Status: NEW
```

---

## Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log` with automatic rotation (5 MB max per file, 3 backup files kept).

### Log Format

```
2026-03-20 19:13:03 | INFO     | primetrade.client.place_order:203 | Placing order: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.01}
2026-03-20 19:13:03 | INFO     | primetrade.client.place_order:205 | Order placed successfully: orderId=12898741666, status=NEW
```

Each log line includes: timestamp, log level, module.function:line number, and the message.

### Sample Log Files

Real execution logs are included in the `logs/` directory:

- `logs/sample_market_order.log` - Log from a MARKET BUY of 0.01 BTCUSDT (orderId: 12898741666)
- `logs/sample_limit_order.log` - Log from a LIMIT SELL of 0.1 ETHUSDT at $4000 (orderId: 8581922789)

### Viewing Logs

```bash
# Windows
type logs\trading_bot.log

# macOS/Linux
cat logs/trading_bot.log
```

---

## Error Handling

The application handles three categories of errors:

| Error Type | Example | How It's Handled |
|---|---|---|
| **Validation errors** | Invalid symbol, missing price for LIMIT order | `ValidationError` raised before API call, clear message shown |
| **API errors** | Invalid API key, insufficient balance, invalid symbol on exchange | `BinanceAPIError` with Binance error code and message |
| **Network errors** | Connection timeout, DNS failure | `requests.ConnectionError` / `requests.Timeout` caught and logged |

All errors are:
1. Displayed to the user with a colored error message
2. Logged to the log file with full details
3. Exit with code 1 so scripts can detect failures

---

## Assumptions

1. **Testnet only** - This bot is designed exclusively for the Binance Futures Testnet (`https://testnet.binancefuture.com`). It should not be used with real funds.
2. **USDT-M Futures** - All orders target the USDT-margined futures market.
3. **No position management** - The bot places individual orders. It does not manage open positions, implement trading strategies, or track PnL over time.
4. **Symbol format validation** - Symbols are validated locally for format (uppercase letters, 4-20 characters). Actual symbol existence is validated by the Binance API.
5. **Time in Force** - Defaults to GTC (Good Till Cancel) for limit orders. IOC (Immediate or Cancel) and FOK (Fill or Kill) are also supported via the `--tif` flag.
6. **Stop-Limit implementation** - Uses the Binance `STOP` order type with both `price` (limit price) and `stopPrice` (trigger price) parameters.
7. **Credentials** - API credentials are loaded from environment variables or a `.env` file.

---

## Features Summary

### Core Features
- Place **Market** orders (instant execution at best price)
- Place **Limit** orders (execute at specified price, with GTC/IOC/FOK)
- Support both **BUY** and **SELL** sides
- CLI input via **Click** with full argument validation
- Formatted output showing order request summary and response details
- Structured logging to rotating log file
- Exception handling for validation, API, and network errors

### Bonus Features
- **Stop-Limit order type** - Third order type with stop trigger price
- **Interactive mode** - Step-by-step guided order placement with prompts
- **Price check command** - Quick current price lookup
- **Account info command** - View testnet account balances
- **Colored CLI output** - Visual distinction for success/error messages
- **Debug log level** - Verbose logging for troubleshooting

---

## CLI Reference

### `order` Command Options

| Flag | Required | Description |
|---|---|---|
| `-s, --symbol` | Yes | Trading pair (e.g., BTCUSDT, ETHUSDT) |
| `-S, --side` | Yes | BUY or SELL |
| `-t, --order-type` | Yes | MARKET, LIMIT, or STOP_LIMIT |
| `-q, --quantity` | Yes | Order quantity (e.g., 0.01) |
| `-p, --price` | For LIMIT/STOP_LIMIT | Limit price |
| `--stop-price` | For STOP_LIMIT | Stop trigger price |
| `--tif` | No (default: GTC) | Time in force: GTC, IOC, or FOK |

### Global Options

| Flag | Description |
|---|---|
| `--log-level` | Set logging verbosity: DEBUG, INFO, WARNING, ERROR |
| `--help` | Show help text |

---

## License

This project is for evaluation and testnet purposes only.
