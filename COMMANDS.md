# PrimeTrade Bot — Project Overview & Command Reference

---

## Project Introduction

PrimeTrade Bot is a Python command-line trading bot that places real orders on the **Binance Futures Testnet (USDT-M)**. It was built as a task to demonstrate the ability to integrate with a financial API, write clean structured code, and handle real-world concerns like input validation, error handling, and logging.

### What Problem Does It Solve?

Instead of manually logging into the Binance website, navigating to the trading page, and filling out order forms, you can place any order with a single terminal command:

```
python cli.py order -s BTCUSDT -S BUY -t MARKET -q 0.01
```

This buys 0.01 Bitcoin instantly. The bot handles authentication, request signing, validation, error handling, and logging — all in one step.

### Tech Stack

- **Language:** Python 3.x
- **HTTP Client:** `requests` library for direct REST API calls
- **Authentication:** HMAC-SHA256 request signing (built from scratch, no SDK)
- **CLI Framework:** Click (for argument parsing, help text, colored output)
- **Configuration:** python-dotenv (loads API keys from `.env` file)
- **Logging:** Python's built-in `logging` module with rotating file handler

### Architecture

The project follows a 3-layer architecture where each layer has a single responsibility:

```
cli.py (CLI Layer)  -->  bot/orders.py (Logic Layer)  -->  bot/client.py (API Layer)
```

- **CLI Layer** (`cli.py`) — Handles user interaction. Parses command-line arguments, displays formatted output, catches and displays errors. If you wanted to swap Click for argparse, you'd only change this file.

- **Logic Layer** (`bot/orders.py`) — The brain of the application. Validates all inputs using `bot/validators.py`, constructs the correct API parameters for each order type (Market, Limit, Stop-Limit), calls the API client, and formats the response into readable tables.

- **API Layer** (`bot/client.py`) — Handles all HTTP communication with Binance. Signs every authenticated request with HMAC-SHA256, manages session headers, handles timeouts, and parses error responses into typed exceptions. If Binance changes their API, you'd only change this file.

### Project Files

```
primetrade/
|-- cli.py                   Main entry point — run this to use the bot
|-- bot/
|   |-- __init__.py          Package initializer
|   |-- client.py            Binance API client (HMAC signing, HTTP calls)
|   |-- orders.py            Order logic (validate, build params, format output)
|   |-- validators.py        Input validation (6 validators with clear errors)
|   |-- logging_config.py    Logging setup (rotating file + console)
|-- logs/
|   |-- trading_bot.log          Runtime log (auto-generated, rotates at 5MB)
|   |-- sample_market_order.log  Real log from a MARKET order execution
|   |-- sample_limit_order.log   Real log from a LIMIT order execution
|-- .env                     Your API credentials (not committed to git)
|-- .env.example             Template showing what credentials are needed
|-- requirements.txt         3 dependencies: requests, click, python-dotenv
|-- README.md                Setup guide and documentation
|-- COMMANDS.md              This file
```

### Supported Order Types

1. **MARKET** — Executes immediately at the best available price. You don't specify a price. Good for when you want to get in or out of a position right now.

2. **LIMIT** — Sits on the order book and waits until the market reaches your specified price. Good for when you want a specific entry or exit price and are willing to wait.

3. **STOP_LIMIT** (Bonus) — A conditional order. It stays dormant until the market hits a trigger price (stop price), then it places a limit order at your specified price. Good for breakout strategies.

### Features Completed

**Core requirements (all met):**
- Market and Limit orders on Binance Futures Testnet
- Both BUY and SELL sides
- CLI with input validation (symbol, side, type, quantity, price)
- Formatted output (request summary, response details, success/failure)
- Structured code (separate client, logic, and CLI layers)
- Logging to rotating file
- Exception handling (validation, API, network errors)

**Bonus features (two implemented):**
- Stop-Limit as a third order type
- Enhanced CLI with interactive mode, price checking, account info, colored output

---

## Command Reference

This section explains every command the bot supports, what each flag means,
and what output to expect.

---

## 1. Show All Commands

```
python cli.py --help
```

**What it does:** Displays the list of all available commands and global options.

**Global options:**
- `--log-level` — Controls how much logging you see. Options:
  - `DEBUG` — Shows everything including raw API requests/responses
  - `INFO` — Default. Shows key events like order placed, price fetched
  - `WARNING` — Only shows warnings and errors
  - `ERROR` — Only shows errors

---

## 2. Show Order Command Help

```
python cli.py order --help
```

**What it does:** Shows all the flags available for placing an order and what each one means.

---

## 3. Market Buy Order

```
python cli.py order -s BTCUSDT -S BUY -t MARKET -q 0.01
```

**What it does:** Buys 0.01 Bitcoin immediately at the current market price.

**Flag breakdown:**
- `-s BTCUSDT` — The trading pair. BTCUSDT means you're trading Bitcoin against USDT (Tether, a stablecoin pegged to the US dollar).
- `-S BUY` — The side. BUY means you're buying Bitcoin.
- `-t MARKET` — The order type. MARKET means execute immediately at the best available price. You don't specify a price — you just get whatever the market is offering right now.
- `-q 0.01` — The quantity. You want to buy 0.01 BTC.

**What to expect:**
- Status will be `FILLED` — market orders execute instantly
- You'll see the average price you actually got
- You'll see the total cost in USDT (price x quantity)
- A new order ID is assigned by Binance

**Example output:**
```
[PRICE] Current BTCUSDT price: 70023.80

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
|  Order ID   : 12899586570                   |
|  Symbol     : BTCUSDT                       |
|  Side       : BUY                           |
|  Type       : MARKET                        |
|  Status     : FILLED                        |
|  Orig Qty   : 0.010                         |
|  Exec Qty   : 0.010                         |
|  Avg Price  : 70023.88000                   |
|  Total Cost : 700.23880                     |
|  TIF        : GTC                           |
+---------------------------------------------+

[SUCCESS] Order 12899586570 placed successfully! Status: FILLED
```

---

## 4. Market Sell Order

```
python cli.py order -s BTCUSDT -S SELL -t MARKET -q 0.01
```

**What it does:** Sells 0.01 Bitcoin immediately at the current market price.

**Flag breakdown:**
- `-s BTCUSDT` — Trading pair (Bitcoin/USDT)
- `-S SELL` — You're selling Bitcoin this time
- `-t MARKET` — Execute immediately at market price
- `-q 0.01` — Sell 0.01 BTC

**What to expect:**
- Status: `FILLED`
- You'll see how much USDT you received from the sale

---

## 5. Limit Sell Order

```
python cli.py order -s ETHUSDT -S SELL -t LIMIT -q 0.1 -p 4000
```

**What it does:** Places a sell order for 0.1 Ethereum that will only execute when ETH reaches $4,000. The order sits on the order book and waits.

**Flag breakdown:**
- `-s ETHUSDT` — Trading pair (Ethereum/USDT)
- `-S SELL` — You want to sell ETH
- `-t LIMIT` — A limit order. Unlike MARKET, this doesn't execute immediately. It waits until the price reaches your target.
- `-q 0.1` — Sell 0.1 ETH
- `-p 4000` — Your target price. The order fills only when ETH reaches $4,000

**What to expect:**
- Status will be `NEW` — the order is sitting on the order book, waiting
- No execution details yet (no Exec Qty or Avg Price) because nothing has been filled
- The order stays active until the price is reached OR you cancel it

**Why NEW and not FILLED?**
If ETH is currently $2,100 and your sell limit is $4,000, the order can't fill yet. It will wait on the order book until ETH rises to $4,000. If it never reaches that price, the order stays open indefinitely (because TIF is GTC — Good Till Cancel).

**Example output:**
```
[PRICE] Current ETHUSDT price: 2136.12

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
|  Order ID   : 8582252093                    |
|  Symbol     : ETHUSDT                       |
|  Side       : SELL                          |
|  Type       : LIMIT                         |
|  Status     : NEW                           |
|  Orig Qty   : 0.100                         |
|  Price      : 4000.00                       |
|  TIF        : GTC                           |
+---------------------------------------------+

[SUCCESS] Order 8582252093 placed successfully! Status: NEW
```

---

## 6. Limit Buy Order

```
python cli.py order -s BTCUSDT -S BUY -t LIMIT -q 0.01 -p 60000
```

**What it does:** Places a buy order for 0.01 BTC that will only execute when BTC drops to $60,000. You're trying to buy at a lower price than the current market.

**Flag breakdown:**
- `-s BTCUSDT` — Trading pair
- `-S BUY` — You want to buy
- `-t LIMIT` — Wait for a specific price
- `-q 0.01` — Buy 0.01 BTC
- `-p 60000` — Only buy when BTC drops to $60,000

**What to expect:**
- Status: `NEW` — waiting for BTC to drop to $60,000
- If BTC is currently $70,000, this order will wait on the order book

---

## 7. Stop-Limit Order (Bonus Feature)

```
python cli.py order -s BTCUSDT -S BUY -t STOP_LIMIT -q 0.01 -p 90000 --stop-price 89000
```

**What it does:** A conditional order. When Bitcoin hits $89,000 (the stop/trigger price), it automatically places a limit buy order at $90,000.

**Flag breakdown:**
- `-s BTCUSDT` — Trading pair
- `-S BUY` — Buy side
- `-t STOP_LIMIT` — This is the bonus order type. It combines a stop trigger with a limit order.
- `-q 0.01` — Buy 0.01 BTC
- `-p 90000` — The limit price. Once triggered, the buy order will be placed at this price.
- `--stop-price 89000` — The trigger price. The limit order only gets created when BTC reaches this level.

**How it works in practice:**
1. BTC is at $70,000 right now — nothing happens
2. BTC rises to $89,000 — the stop is triggered
3. A limit buy order at $90,000 is automatically placed
4. If BTC reaches $90,000, the order fills

**Why use this?**
It's a breakout strategy. You believe that if BTC breaks through $89,000, it will keep going up, so you want to buy at $90,000. But if BTC never reaches $89,000, you don't want to have an order sitting on the book.

**What to expect:**
- Status: `NEW` — the stop hasn't been triggered yet
- The order is dormant until the stop price is hit

---

## 8. Check Current Price

```
python cli.py price -s BTCUSDT
```

**What it does:** Fetches and displays the current price of Bitcoin from the Binance Futures Testnet. No order is placed — it's just a price lookup.

**Flag breakdown:**
- `-s BTCUSDT` — The trading pair you want to check

**What to expect:**
```
[PRICE] Current BTCUSDT price: 70023.80
```

**Other examples:**
```
python cli.py price -s ETHUSDT    # Check Ethereum price
python cli.py price -s BNBUSDT    # Check BNB price
python cli.py price -s SOLUSDT    # Check Solana price
```

---

## 9. Check Account Balances

```
python cli.py account
```

**What it does:** Shows your testnet account balances — how much USDT, BTC, ETH, etc. you have in your futures wallet.

**What to expect:**
```
+---------------------------------------------+
|             ACCOUNT INFORMATION             |
+---------------------------------------------+
|  USDT       Balance: 50000.0              |
|             Unrealized PnL: 0.00          |
+---------------------------------------------+
```

---

## 10. Interactive Mode (Bonus Feature)

```
python cli.py interactive
```

**What it does:** Launches a step-by-step guided order placement. Instead of typing all flags at once, it asks you each parameter one by one.

**What to expect:**
```
>> Interactive Order Mode

  Symbol [BTCUSDT]:          <-- type your symbol or press Enter for default
  [PRICE] Current BTCUSDT price: 70023.80
  Side (BUY/SELL):           <-- type BUY or SELL
  Order Type:                <-- type MARKET, LIMIT, or STOP_LIMIT
  Quantity:                  <-- type the amount
  Confirm order? [Y/n]:     <-- type Y to place or N to cancel
```

**When to use:** When you don't want to remember all the CLI flags, or when you're demonstrating the bot to someone and want to show each step clearly.

---

## 11. Debug Mode

```
python cli.py --log-level DEBUG order -s BTCUSDT -S BUY -t MARKET -q 0.01
```

**What it does:** Same as a normal market order, but with verbose logging. You'll see the raw API request parameters, the full HTTP response body, and detailed timing information in the console.

**Flag breakdown:**
- `--log-level DEBUG` — This is a GLOBAL option (before the command name). It turns on verbose logging so you can see everything happening under the hood.

**When to use:** When debugging — if an order fails and you want to see exactly what was sent to the API and what came back.

---

## 12. Error Handling Demo

```
python cli.py order -s BTCUSDT -S BUY -t LIMIT -q 0.01
```

**What it does:** This will FAIL on purpose. It tries to place a LIMIT order without specifying a price (the `-p` flag is missing).

**What to expect:**
```
[VALIDATION ERROR] Price is required and must be positive for LIMIT orders.
```

**Why it matters:** The validator catches the mistake before the API is ever called. No network request is wasted. The error message tells you exactly what's wrong and how to fix it.

---

## 13. View Log Files

```
type logs\trading_bot.log
```

**What it does:** Displays the full runtime log file. Every API request, response, and error is recorded here.

**Log format explained:**
```
2026-03-20 20:17:57 | INFO | primetrade.client.place_order:203 | Placing order: {...}
```
- `2026-03-20 20:17:57` — When it happened
- `INFO` — Log level (INFO, ERROR, DEBUG, WARNING)
- `primetrade.client.place_order:203` — Which module, which function, which line number
- `Placing order: {...}` — The actual message with full details

**View sample logs:**
```
type logs\sample_market_order.log
type logs\sample_limit_order.log
```

These are clean sample logs from real executions — one market order, one limit order.

---

## Cheat Sheet — Copy & Paste

```bash
# Help
python cli.py --help
python cli.py order --help

# Market orders
python cli.py order -s BTCUSDT -S BUY -t MARKET -q 0.01
python cli.py order -s BTCUSDT -S SELL -t MARKET -q 0.01

# Limit orders
python cli.py order -s ETHUSDT -S SELL -t LIMIT -q 0.1 -p 4000
python cli.py order -s BTCUSDT -S BUY -t LIMIT -q 0.01 -p 60000

# Stop-limit order (bonus)
python cli.py order -s BTCUSDT -S BUY -t STOP_LIMIT -q 0.01 -p 90000 --stop-price 89000

# Utilities
python cli.py price -s BTCUSDT
python cli.py account
python cli.py interactive

# Debug mode
python cli.py --log-level DEBUG order -s BTCUSDT -S BUY -t MARKET -q 0.01

# View logs
type logs\trading_bot.log
type logs\sample_market_order.log
type logs\sample_limit_order.log

# Error handling demo
python cli.py order -s BTCUSDT -S BUY -t LIMIT -q 0.01
```
