import asyncio
from sqlalchemy import select
from app.db.session import get_db
from app.db.models import BotModel
from app.modules.bots.engine import dispatch

async def restart_bots():
    async with get_db() as session:
        result = await session.execute(select(BotModel).where(BotModel.status == "RUNNING"))
        bots = result.scalars().all()
        for bot in bots:
            print(f"Restarting bot {bot.id}")
            await dispatch(bot.id, "RUNNING", bot.user_id)

asyncio.run(restart_bots())
