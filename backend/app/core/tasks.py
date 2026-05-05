import asyncio
import logging
from datetime import datetime
from sqlalchemy.future import select

from app.core.redis import get_redis
from app.db.session import get_db
from app.db.models import ApiKeyModel, PortfolioHistoryModel
from app.services.live.exchange import get_binance_client
from app.core.security import decrypt_api_key

logger = logging.getLogger(__name__)

async def run_portfolio_snapshot() -> None:
    """
    Executes the background snapshot logic.
    For MVP, connects to DB, finds all users with testnet keys, securely
    invokes CCXT to fetch exactly the total balance, and pushes to
    PortfolioHistoryModel.
    """
    logger.info("Executing periodic testnet portfolio snapshot.")
    
    # We use sync session block here if needed, but since we are in async, 
    # we should get an async session directly wrapper.
    # Wait, get_db is an async generator inside deps, but we can do it manually.
    
    async with get_db() as session:
        if session is None:
            return
        
        from app.db.models import UserSettingsModel, UserModel, BotModel, PaperTradeLedgerModel
        from sqlalchemy import func
        
        # 1. Fetch all unique users
        result = await session.execute(select(UserModel.id))
        user_ids = result.scalars().all()
        
        if not user_ids:
            return

        snapshot_timestamp = datetime.utcnow()
        new_records = []
        user_live_keys = []
        
        for uid in user_ids:
            # 1. Fetch user to calculate pure virtual balance for TESTNET
            user = await session.get(UserModel, uid)
            if user:
                prefs = user.trading_preferences or {}
                default_capital = float(prefs.get("defaultCapital", 10000.0))
                
                # Sum realized PNL from paper ledger
                pnl_result = await session.execute(
                    select(func.sum(PaperTradeLedgerModel.realized_pnl))
                    .join(BotModel, PaperTradeLedgerModel.bot_id == BotModel.id)
                    .where(BotModel.user_id == uid, BotModel.environment == "TESTNET")
                )
                total_pnl = pnl_result.scalar_one_or_none() or 0.0
                testnet_balance = default_capital + float(total_pnl)
                
                new_records.append(
                    PortfolioHistoryModel(
                        user_id=uid,
                        environment="TESTNET",
                        total_balance=testnet_balance,
                        timestamp=snapshot_timestamp,
                    )
                )

            # 2. Fetch Live keys for MAINNET snapshot
            key_result = await session.execute(select(UserSettingsModel).where(UserSettingsModel.user_id == uid))
            user_settings = key_result.scalar_one_or_none()
            
            if user_settings and user_settings.binance_api_key and user_settings.binance_secret:
                dec_key = decrypt_api_key(user_settings.binance_api_key)
                dec_secret = decrypt_api_key(user_settings.binance_secret)
                user_live_keys.append((uid, dec_key, dec_secret))
                
    # Outside the DB session: Make CCXT network calls
    for uid, dec_key, dec_secret in user_live_keys:
        try:
            exchange = get_binance_client(dec_key, dec_secret, sandbox=False)
            try:
                balance = await exchange.fetch_balance()
                live_balance = balance.get("total", {}).get("USDT", 0.0)
                
                new_records.append(
                    PortfolioHistoryModel(
                        user_id=uid,
                        environment="MAINNET",
                        total_balance=live_balance,
                        timestamp=snapshot_timestamp,
                    )
                )
                logger.debug(f"Fetched MAINNET {live_balance} for User {uid} via CCXT")
            finally:
                await exchange.close()
        except Exception as e:
            logger.error(f"Failed pulling live MAINNET balance for User {uid}: {e}")
            
    # Open a new DB session to insert the results
    async with get_db() as session:
        if session is not None and new_records:
            session.add_all(new_records)
            await session.commit()
            logger.info(f"Inserted {len(new_records)} portfolio snapshots.")

async def portfolio_snapshot_task() -> None:
    """
    Long-running background task that attempts to record portfolio values
    every 15 minutes. Uses Redis distributed lock `SETNX` so multiple uviorn
    workers don't duplicate the table rows.
    """
    redis_client = get_redis()
    interval_seconds = 1 * 60  # 1 minute

    while True:
        try:
            if redis_client:
                # Attempt to get a 50-second lock.
                # If True, we execute. If False, another worker handles it.
                lock_acquired = await redis_client.set(
                    "paper_snapshot_lock", 
                    "LOCKED", 
                    nx=True, 
                    ex=50
                )
            else:
                # If Redis is unset, just execute it locally.
                # In production with multiple workers, Redis is strictly required.
                lock_acquired = True

            if lock_acquired:
                await run_portfolio_snapshot()
        except Exception as e:
            logger.error(f"Error in portfolio snapshot background task: {e}")
        
        await asyncio.sleep(interval_seconds)
