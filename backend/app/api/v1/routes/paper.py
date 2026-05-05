"""
app/api/v1/routes/paper.py
──────────────────────────
Paper Trading endpoints.
"""
import datetime
import logging
import random
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.auth import get_current_user
from app.db.session import get_db
from app.core.security import encrypt_api_key, decrypt_api_key
from app.db.models import BotModel, PaperTradeLedgerModel, ApiKeyModel, StrategyModel, PortfolioHistoryModel, UserSettingsModel, UserModel
from app.services.market_data.binance import get_binance_testnet_client
import ccxt.async_support as ccxt

router = APIRouter(prefix="/paper", tags=["Paper Trading"])

class KeySubmit(BaseModel):
    api_key: str
    secret: str

class PaperBotResponse(BaseModel):
    id: str
    name: str
    pair: str
    strategy: str
    pnl: float
    isWin: bool
    uptime: str
    status: str

class PaperLedgerResponse(BaseModel):
    pair: str
    bot_name: str
    side: str
    price: float
    time: str
    pnl: float
    isWin: bool

@router.get("/bots", response_model=List[PaperBotResponse])
async def get_paper_bots(user_id: str = Depends(get_current_user)):
    """Fetch all bots where environment='TESTNET'"""
    async with get_db() as session:
        result = await session.execute(
            select(BotModel, StrategyModel)
            .join(StrategyModel, BotModel.strategy_id == StrategyModel.id)
            .options(selectinload(BotModel.state))
            .where(BotModel.user_id == user_id, BotModel.environment == "TESTNET")
        )
        rows = result.all()

        bots = []
        for bot, strategy in rows:
            # uptime based on created_at
            now = datetime.datetime.now(datetime.timezone.utc)
            delta = now - bot.created_at
            days, seconds = delta.days, delta.seconds
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            if days > 0:
                uptime = f"{days}d {hours}h"
            else:
                uptime = f"{hours}h {minutes}m"

            # pnl logic
            state = getattr(bot, "state", None)
            realized = float(state.daily_realized_pnl) if state else 0.0
            unrealized = float(state.daily_unrealized_pnl) if state else 0.0
            pnl = realized + unrealized

            bots.append(PaperBotResponse(
                id=bot.id,
                name=bot.name,
                pair=bot.symbol,
                strategy=strategy.name,
                pnl=pnl,
                isWin=(pnl >= 0),
                uptime=uptime,
                status=bot.status
            ))
        return bots

@router.get("/ledger", response_model=List[PaperLedgerResponse])
async def get_paper_ledger(user_id: str = Depends(get_current_user)):
    """Query the PaperTradeLedgerModel for the user"""
    async with get_db() as session:
        result = await session.execute(
            select(PaperTradeLedgerModel, BotModel)
            .join(BotModel, PaperTradeLedgerModel.bot_id == BotModel.id)
            .where(BotModel.user_id == user_id)
            .order_by(PaperTradeLedgerModel.timestamp.desc())
        )
        rows = result.all()

        return [
            PaperLedgerResponse(
                pair=entry.pair,
                bot_name=bot.name,
                side=entry.side,
                price=float(entry.execution_price),
                time=entry.timestamp.isoformat(),
                pnl=float(entry.realized_pnl) if entry.realized_pnl is not None else 0.0,
                isWin=bool(entry.is_win) if entry.is_win is not None else False
            )
            for entry, bot in rows
        ]

@router.post("/keys", status_code=status.HTTP_200_OK)
async def submit_paper_keys(body: KeySubmit, user_id: str = Depends(get_current_user)):
    """Accept and encrypt keys, verify them first"""
    exchange = get_binance_testnet_client(body.api_key, body.secret)
    try:
        await exchange.fetch_balance()
    except Exception as e:
        try:
            await exchange.close()
        except Exception:
            pass
        raise HTTPException(status_code=400, detail=f"Invalid testnet keys: {str(e)}")
    
    try:
        await exchange.close()
    except Exception:
        pass

    # We no longer use submit_paper_keys since the modal is removed, but keep it just in case.
    async with get_db() as session:
        result = await session.execute(select(UserSettingsModel).where(UserSettingsModel.user_id == user_id))
        existing_key = result.scalar_one_or_none()

        enc_key = encrypt_api_key(body.api_key)
        enc_secret = encrypt_api_key(body.secret)

        if existing_key:
            existing_key.binance_api_key = enc_key
            existing_key.binance_secret = enc_secret
        else:
            new_key = UserSettingsModel(
                user_id=user_id,
                binance_api_key=enc_key,
                binance_secret=enc_secret
            )
            session.add(new_key)
        await session.commit()
    return {"message": "Keys saved securely"}

@router.delete("/keys", status_code=status.HTTP_200_OK)
async def revoke_paper_keys(user_id: str = Depends(get_current_user)):
    """Delete the user's paper trading API keys"""
    async with get_db() as session:
        result = await session.execute(select(UserSettingsModel).where(UserSettingsModel.user_id == user_id))
        existing_key = result.scalar_one_or_none()
        
        if existing_key:
            existing_key.binance_api_key = None
            existing_key.binance_secret = None
            await session.commit()
            
    return {"message": "Keys revoked successfully"}

@router.post("/reset", status_code=status.HTTP_200_OK)
async def reset_paper_balance(user_id: str = Depends(get_current_user)):
    """Reset the virtual balance by deleting testnet history and ledgers."""
    from sqlalchemy import delete
    async with get_db() as session:
        # Delete portfolio history
        await session.execute(
            delete(PortfolioHistoryModel)
            .where(PortfolioHistoryModel.user_id == user_id)
            .where(PortfolioHistoryModel.environment == "TESTNET")
        )
        
        # We need to delete PaperTradeLedger records, which are linked to BotModel
        # We can find all testnet bots for the user
        result = await session.execute(
            select(BotModel.id)
            .where(BotModel.user_id == user_id)
            .where(BotModel.environment == "TESTNET")
        )
        bot_ids = result.scalars().all()
        
        if bot_ids:
            await session.execute(
                delete(PaperTradeLedgerModel)
                .where(PaperTradeLedgerModel.bot_id.in_(bot_ids))
            )
            
        await session.commit()
        
    return {"message": "Virtual balance reset successfully"}

@router.get("/portfolio")
async def get_paper_portfolio(
    tf: str = "1D",
    user_id: str = Depends(get_current_user)
):
    # ── Calculate Virtual Real-time Point ────────────────────────────────────
    from sqlalchemy import func
    async with get_db() as session:
        pnl_result = await session.execute(
            select(func.sum(PaperTradeLedgerModel.realized_pnl))
            .join(BotModel, PaperTradeLedgerModel.bot_id == BotModel.id)
            .where(BotModel.user_id == user_id, BotModel.environment == "TESTNET")
        )
        total_pnl = pnl_result.scalar_one_or_none() or 0.0
        
        user = await session.get(UserModel, user_id)
        prefs = user.trading_preferences or {}
        default_capital = float(prefs.get("defaultCapital", 10000.0))
        
        tot_usdt = default_capital + float(total_pnl)

    # ── Time-window selection ─────────────────────────────────────────────────
    now = datetime.datetime.now(datetime.timezone.utc)
    if tf == "1H":
        start_time = now - datetime.timedelta(hours=1)
        time_fmt = "%H:%M"
    elif tf == "4H":
        start_time = now - datetime.timedelta(hours=4)
        time_fmt = "%H:%M"
    elif tf == "1W":
        start_time = now - datetime.timedelta(days=7)
        time_fmt = "%b %d"
    else:  # "1D" default
        start_time = now - datetime.timedelta(hours=24)
        time_fmt = "%H:%M"

    # ── Fetch history from DB ─────────────────────────────────────────────────
    async with get_db() as session:
        result = await session.execute(
            select(PortfolioHistoryModel)
            .where(PortfolioHistoryModel.user_id == user_id)
            .where(PortfolioHistoryModel.environment == "TESTNET")
            .where(PortfolioHistoryModel.timestamp >= start_time)
            .order_by(PortfolioHistoryModel.timestamp.asc())
        )
        history = result.scalars().all()

    data = [
        {"name": record.timestamp.strftime(time_fmt), "equity": round(float(record.total_balance), 2)}
        for record in history
    ]

    # Append real-time point only when the live fetch succeeded
    if tot_usdt is not None:
        data.append({"name": now.strftime(time_fmt), "equity": round(tot_usdt, 2)})

    # If we have no data at all, return a single zero-equity placeholder so
    # the chart component never receives an empty array.
    if not data:
        data.append({"name": now.strftime(time_fmt), "equity": 0.0})

    # Ensure Recharts has at least 2 points to draw an Area chart
    if len(data) == 1:
        first_copy = data[0].copy()
        first_copy["name"] = "Start"
        
        # To get the real "Start" balance, subtract all realized PNL that occurred in this timeframe
        # from the current live equity.
        from sqlalchemy import func
        async with get_db() as session:
            if session:
                pnl_result = await session.execute(
                    select(func.sum(PaperTradeLedgerModel.realized_pnl))
                    .join(BotModel, PaperTradeLedgerModel.bot_id == BotModel.id)
                    .where(BotModel.user_id == user_id, BotModel.environment == "TESTNET")
                    .where(PaperTradeLedgerModel.timestamp >= start_time)
                )
                tf_pnl = pnl_result.scalar_one_or_none() or 0.0
                first_copy["equity"] = round(float(data[0]["equity"]) - float(tf_pnl), 2)
            else:
                first_copy["equity"] = float(data[0]["equity"])
                
        data.insert(0, first_copy)

    return data
