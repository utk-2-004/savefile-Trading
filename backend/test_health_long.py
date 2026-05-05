import httpx
import asyncio

async def test():
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.get("http://localhost:8000/api/v1/health")
            print("Status:", resp.status_code)
            print("Body:", resp.text)
    except Exception as e:
        print("Error Type:", type(e).__name__)
        print("Error Msg:", str(e))

asyncio.run(test())
