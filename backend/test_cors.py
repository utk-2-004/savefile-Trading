import httpx
import asyncio

async def test():
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.options("http://localhost:8000/api/v1/paper/bots", headers={"Origin": "http://localhost:5174", "Access-Control-Request-Method": "GET"})
            print(resp.status_code)
            print(resp.headers)
    except Exception as e:
        print("Error:", e)

asyncio.run(test())
