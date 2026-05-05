import asyncio
import ccxt.async_support as ccxt
import aiohttp

async def test():
    exchange = ccxt.binance({
        "enableRateLimit": True,
        "options": {
            "defaultType": "spot",
        }
    })
    
    connector = aiohttp.TCPConnector(resolver=aiohttp.ThreadedResolver())
    exchange.session = aiohttp.ClientSession(connector=connector)
    
    exchange.set_sandbox_mode(True)
    try:
        print("Fetching candles...")
        candles = await exchange.fetch_ohlcv("BTC/USDT", timeframe='1m', limit=5)
        print("Success, got", len(candles), "candles")
    except Exception as e:
        print("Error:", e)
    finally:
        await exchange.close()

asyncio.run(test())
