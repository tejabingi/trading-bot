from fastapi import FastAPI
from bot.client import BinanceFuturesClient
from bot.orders import OrderService
from bot.logging_config import setup_logging
from bot.exceptions import TradingBotError, ValidationError
import os
from dotenv import load_dotenv

app = FastAPI()


def get_service():
    load_dotenv()
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    logger = setup_logging("logs/trading_bot.log")
    client = BinanceFuturesClient(
        api_key=api_key,
        api_secret=api_secret,
        logger=logger
    )

    return OrderService(client, logger=logger)


@app.get("/")
def home():
    return {"message": "Trading Bot is running"}


@app.get("/ping")
def ping():
    service = get_service()
    service.client.ping()
    return {"status": "Connected"}


@app.post("/place-order")
def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str = None
):
    service = get_service()
    result = service.place_order(symbol, side, order_type, quantity, price)
    return result

    from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Hello"}