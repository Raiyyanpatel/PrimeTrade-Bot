"""
CLI entry point for PrimeTrade Bot.

Provides a polished command-line interface using Click for placing
orders on the Binance Futures Testnet.
"""

import os
import sys
import click
import logging
from dotenv import load_dotenv

# Load .env file if present (for API credentials)
load_dotenv()

from bot.logging_config import setup_logging
from bot.client import BinanceClient, BinanceAPIError
from bot.orders import place_order, get_current_price
from bot.validators import ValidationError


# --- Helpers -------------------------------------------------------

def _get_client() -> BinanceClient:
    """
    Create a BinanceClient from environment variables.

    Requires BINANCE_API_KEY and BINANCE_API_SECRET to be set.
    """
    api_key = os.environ.get("BINANCE_API_KEY", "")
    api_secret = os.environ.get("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        click.echo(
            click.style(
                "\n[ERROR] BINANCE_API_KEY and BINANCE_API_SECRET environment "
                "variables must be set.\n\n"
                "  Set them with:\n"
                "    set BINANCE_API_KEY=your_key\n"
                "    set BINANCE_API_SECRET=your_secret\n",
                fg="red",
            )
        )
        sys.exit(1)

    return BinanceClient(api_key=api_key, api_secret=api_secret)


def _print_banner():
    """Print the application banner."""
    banner = r"""
  +==========================================================+
  |                                                          |
  |   ____       _                 _____              _      |
  |  |  _ \ _ __(_)_ __ ___   ___|_   _| __ __ _  __| | ___ |
  |  | |_) | '__| | '_ ` _ \ / _ \ | || '__/ _` |/ _` |/ _ \|
  |  |  __/| |  | | | | | | |  __/ | || | | (_| | (_| |  __/|
  |  |_|   |_|  |_|_| |_| |_|\___| |_||_|  \__,_|\__,_|\___|
  |                                                          |
  |            Binance Futures Testnet (USDT-M)              |
  |                    TRADE BOT v1.0                        |
  |                                                          |
  +==========================================================+
    """
    click.echo(click.style(banner, fg="cyan"))


# --- CLI Group -----------------------------------------------------

@click.group()
@click.option(
    "--log-level",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False),
    default="INFO",
    help="Set the logging level.",
)
def cli(log_level):
    """
    PrimeTrade Bot -- Binance Futures Testnet Trading CLI

    Place MARKET, LIMIT, and STOP-LIMIT orders on the Binance
    Futures Testnet with structured logging and error handling.
    """
    setup_logging(level=log_level)
    _print_banner()


# --- Order Command -------------------------------------------------

@cli.command()
@click.option(
    "-s", "--symbol",
    required=True,
    type=str,
    help="Trading pair symbol (e.g., BTCUSDT).",
)
@click.option(
    "-S", "--side",
    required=True,
    type=click.Choice(["BUY", "SELL"], case_sensitive=False),
    help="Order side: BUY or SELL.",
)
@click.option(
    "-t", "--order-type",
    "order_type",
    required=True,
    type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT"], case_sensitive=False),
    help="Order type: MARKET, LIMIT, or STOP_LIMIT.",
)
@click.option(
    "-q", "--quantity",
    required=True,
    type=float,
    help="Order quantity.",
)
@click.option(
    "-p", "--price",
    type=float,
    default=None,
    help="Limit price (required for LIMIT and STOP_LIMIT orders).",
)
@click.option(
    "--stop-price",
    type=float,
    default=None,
    help="Stop trigger price (required for STOP_LIMIT orders).",
)
@click.option(
    "--tif",
    type=click.Choice(["GTC", "IOC", "FOK"], case_sensitive=False),
    default="GTC",
    help="Time in force for LIMIT orders (default: GTC).",
)
def order(symbol, side, order_type, quantity, price, stop_price, tif):
    """
    Place a new order on Binance Futures Testnet.

    \b
    Examples:
      # Market buy 0.01 BTC
      python cli.py order -s BTCUSDT -S BUY -t MARKET -q 0.01

      # Limit sell 0.5 ETH at $2000
      python cli.py order -s ETHUSDT -S SELL -t LIMIT -q 0.5 -p 2000

      # Stop-limit buy 0.01 BTC, trigger at $65000, limit at $65500
      python cli.py order -s BTCUSDT -S BUY -t STOP_LIMIT -q 0.01 -p 65500 --stop-price 65000
    """
    logger = logging.getLogger("primetrade.cli")

    try:
        client = _get_client()

        # Show current price before order
        try:
            get_current_price(client, symbol.upper())
        except Exception:
            pass  # Non-critical -- continue with the order

        # Place the order
        response = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            time_in_force=tif.upper(),
        )

    except ValidationError as e:
        click.echo(click.style(f"\n[VALIDATION ERROR] {e}\n", fg="red"))
        logger.error("Validation failed: %s", e)
        sys.exit(1)

    except BinanceAPIError as e:
        click.echo(click.style(f"\n[API ERROR] {e}\n", fg="red"))
        logger.error("API error: %s", e)
        sys.exit(1)

    except Exception as e:
        click.echo(click.style(f"\n[UNEXPECTED ERROR] {e}\n", fg="red"))
        logger.exception("Unexpected error occurred")
        sys.exit(1)


# --- Price Command -------------------------------------------------

@cli.command()
@click.option(
    "-s", "--symbol",
    required=True,
    type=str,
    help="Trading pair symbol (e.g., BTCUSDT).",
)
def price(symbol):
    """
    Fetch the current price for a trading pair.

    \b
    Example:
      python cli.py price -s BTCUSDT
    """
    logger = logging.getLogger("primetrade.cli")

    try:
        client = _get_client()
        get_current_price(client, symbol.upper())
    except BinanceAPIError as e:
        click.echo(click.style(f"\n[API ERROR] {e}\n", fg="red"))
        logger.error("API error: %s", e)
        sys.exit(1)
    except Exception as e:
        click.echo(click.style(f"\n[ERROR] {e}\n", fg="red"))
        logger.exception("Error fetching price")
        sys.exit(1)


# --- Account Command -----------------------------------------------

@cli.command()
def account():
    """
    Display account information and balances.

    Shows USDT and BNB balances from the testnet account.
    """
    logger = logging.getLogger("primetrade.cli")

    try:
        client = _get_client()
        info = client.get_account_info()

        print("\n+---------------------------------------------+")
        print("|             ACCOUNT INFORMATION             |")
        print("+---------------------------------------------+")

        # Show key balances
        assets = info.get("assets", [])
        shown = 0
        for asset in assets:
            balance = float(asset.get("walletBalance", 0))
            if balance > 0:
                name = asset.get("asset", "???")
                unrealized = asset.get("unrealizedProfit", "0")
                print(f"|  {name:<10} Balance: {balance:<20} |")
                print(f"|  {'':10} Unrealized PnL: {unrealized:<13} |")
                shown += 1

        if shown == 0:
            print("|  No assets with positive balance.           |")

        print("+---------------------------------------------+\n")

    except BinanceAPIError as e:
        click.echo(click.style(f"\n[API ERROR] {e}\n", fg="red"))
        logger.error("API error: %s", e)
        sys.exit(1)
    except Exception as e:
        click.echo(click.style(f"\n[ERROR] {e}\n", fg="red"))
        logger.exception("Error fetching account info")
        sys.exit(1)


# --- Interactive Mode -----------------------------------------------

@cli.command()
def interactive():
    """
    Launch interactive order placement mode.

    Step-by-step prompts guide you through placing an order.
    """
    logger = logging.getLogger("primetrade.cli")
    click.echo(click.style("\n>> Interactive Order Mode\n", fg="green", bold=True))

    try:
        client = _get_client()

        # Step 1: Symbol
        symbol = click.prompt(
            click.style("  Symbol", fg="yellow"),
            type=str,
            default="BTCUSDT",
        ).upper()

        # Show current price
        try:
            get_current_price(client, symbol)
        except Exception:
            pass

        # Step 2: Side
        side = click.prompt(
            click.style("  Side (BUY/SELL)", fg="yellow"),
            type=click.Choice(["BUY", "SELL"], case_sensitive=False),
        ).upper()

        # Step 3: Order type
        order_type = click.prompt(
            click.style("  Order Type (MARKET/LIMIT/STOP_LIMIT)", fg="yellow"),
            type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT"], case_sensitive=False),
        ).upper()

        # Step 4: Quantity
        quantity = click.prompt(
            click.style("  Quantity", fg="yellow"),
            type=float,
        )

        # Step 5: Price (if needed)
        order_price = None
        if order_type in ("LIMIT", "STOP_LIMIT"):
            order_price = click.prompt(
                click.style("  Limit Price", fg="yellow"),
                type=float,
            )

        # Step 6: Stop price (if needed)
        stop_price = None
        if order_type == "STOP_LIMIT":
            stop_price = click.prompt(
                click.style("  Stop Trigger Price", fg="yellow"),
                type=float,
            )

        # Confirm
        click.echo("\n" + click.style("  Review your order above. ", fg="cyan"))
        if not click.confirm(click.style("  Confirm order?", fg="yellow"), default=True):
            click.echo(click.style("\n  Order cancelled.\n", fg="red"))
            return

        # Place order
        response = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=order_price,
            stop_price=stop_price,
        )

    except ValidationError as e:
        click.echo(click.style(f"\n[VALIDATION ERROR] {e}\n", fg="red"))
        logger.error("Validation failed: %s", e)
        sys.exit(1)
    except BinanceAPIError as e:
        click.echo(click.style(f"\n[API ERROR] {e}\n", fg="red"))
        logger.error("API error: %s", e)
        sys.exit(1)
    except click.Abort:
        click.echo(click.style("\n\n  Order cancelled.\n", fg="red"))
    except Exception as e:
        click.echo(click.style(f"\n[ERROR] {e}\n", fg="red"))
        logger.exception("Unexpected error in interactive mode")
        sys.exit(1)


# --- Entry Point ---------------------------------------------------

if __name__ == "__main__":
    cli()
