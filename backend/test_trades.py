import asyncio
from sqlalchemy import select
from app.db.session import get_db
from app.db.models import PaperTradeLedgerModel, BotModel

async def test():
    async with get_db() as session:
        result = await session.execute(select(PaperTradeLedgerModel))
        trades = result.scalars().all()
        print("Total Trades:", len(trades))
        for t in trades[-5:]:
            print(t.bot_id, t.pair, t.side, t.execution_price)

asyncio.run(test())
