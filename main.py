import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any

from database import db, create_document, get_documents
from schemas import Instrument, WatchItem, Strategy, BacktestRequest, BacktestResult

app = FastAPI(title="Quant Terminal API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Quant Terminal Backend is live"}

@app.get("/test")
def test_database():
    response = {
        "backend": "✅ Running",
        "database": "❌ Not Available",
        "database_url": "✅ Set" if os.getenv("DATABASE_URL") else "❌ Not Set",
        "database_name": "✅ Set" if os.getenv("DATABASE_NAME") else "❌ Not Set",
        "connection_status": "Not Connected",
        "collections": []
    }

    try:
        if db is not None:
            response["database"] = "✅ Available"
            try:
                response["collections"] = db.list_collection_names()[:20]
                response["database"] = "✅ Connected & Working"
                response["connection_status"] = "Connected"
            except Exception as e:
                response["database"] = f"⚠️ Connected but Error: {str(e)[:60]}"
        else:
            response["database"] = "⚠️ Available but not initialized"
    except Exception as e:
        response["database"] = f"❌ Error: {str(e)[:60]}"

    return response

# --------- Core Endpoints ---------

@app.get("/api/instruments", response_model=List[Instrument])
def list_instruments():
    docs = get_documents("instrument", {}, limit=100)
    return [Instrument(**{k: v for k, v in d.items() if k != "_id"}) for d in docs]

class CreateInstrument(Instrument):
    pass

@app.post("/api/instruments")
def create_instrument(payload: CreateInstrument):
    try:
        _id = create_document("instrument", payload)
        return {"id": _id, "ok": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/watchlist", response_model=List[WatchItem])
def get_watchlist():
    docs = get_documents("watchitem", {}, limit=500)
    return [WatchItem(**{k: v for k, v in d.items() if k != "_id"}) for d in docs]

@app.post("/api/watchlist")
def add_watch(payload: WatchItem):
    try:
        _id = create_document("watchitem", payload)
        return {"id": _id, "ok": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/strategies", response_model=List[Strategy])
def list_strategies():
    docs = get_documents("strategy", {}, limit=200)
    return [Strategy(**{k: v for k, v in d.items() if k != "_id"}) for d in docs]

@app.post("/api/strategies")
def create_strategy(payload: Strategy):
    try:
        _id = create_document("strategy", payload)
        return {"id": _id, "ok": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Placeholder simple backtest to make UI functional without external data vendor
@app.post("/api/backtest", response_model=BacktestResult)
def run_backtest(req: BacktestRequest):
    import math
    import random
    import datetime as dt

    # generate synthetic returns series for demo purposes
    n = 252
    dates = [(dt.date.today() - dt.timedelta(days=(252 - i))).isoformat() for i in range(n)]
    mu = 0.10 / 252.0
    sigma = 0.15 / (252 ** 0.5)
    rets = [random.gauss(mu, sigma) for _ in range(n)]

    equity = []
    eq = req.initial_capital
    for r in rets:
        eq *= (1 + r)
        equity.append(eq)

    stats = {
        "CAGR": (equity[-1] / req.initial_capital) ** (252 / n) - 1,
        "Vol": (sum([(r - mu) ** 2 for r in rets]) / n) ** 0.5 * (252 ** 0.5),
        "Sharpe": (sum(rets) / n) / (sigma) if sigma else 0,
        "MaxDrawdown": min(0, min([(equity[i] / max(equity[: i + 1]) - 1) for i in range(len(equity))]))
    }

    return BacktestResult(
        symbol=req.symbol,
        strategy_id=None,
        equity=[round(x, 2) for x in equity],
        dates=dates,
        returns=[round(r, 6) for r in rets],
        stats=stats,
    )

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
