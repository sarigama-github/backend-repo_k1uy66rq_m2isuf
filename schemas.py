"""
Database Schemas

Define your MongoDB collection schemas here using Pydantic models.
These schemas are used for data validation in your application.

Each Pydantic model represents a collection in your database.
Model name is converted to lowercase for the collection name:
- User -> "user" collection
- Product -> "product" collection
- BlogPost -> "blogs" collection
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

# -------- Quant Terminal Schemas --------

class Instrument(BaseModel):
    """
    Financial instruments (equities, ETFs, crypto, FX, etc.)
    Collection name: "instrument"
    """
    symbol: str = Field(..., description="Ticker or symbol, e.g., AAPL")
    name: Optional[str] = Field(None, description="Display name")
    exchange: Optional[str] = Field(None, description="Exchange or venue")
    asset_class: Optional[str] = Field(None, description="Equity/ETF/Crypto/FX/Bond")

class WatchItem(BaseModel):
    """
    Saved watchlist items
    Collection name: "watchitem"
    """
    symbol: str
    note: Optional[str] = None
    group: Optional[str] = Field("Default", description="Watchlist group name")

class Strategy(BaseModel):
    """
    User-defined strategy definitions
    Collection name: "strategy"
    """
    name: str
    description: Optional[str] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)
    code: Optional[str] = Field(None, description="Pseudo-code or Python-like expression for signals")

class BacktestRequest(BaseModel):
    symbol: str
    start: Optional[str] = Field(None, description="ISO start date")
    end: Optional[str] = Field(None, description="ISO end date")
    initial_capital: float = 100000.0
    parameters: Dict[str, Any] = Field(default_factory=dict)

class BacktestResult(BaseModel):
    """
    Backtest results snapshot
    Collection name: "backtestresult"
    """
    symbol: str
    strategy_id: Optional[str] = None
    equity: List[float]
    dates: List[str]
    returns: List[float]
    stats: Dict[str, Any] = Field(default_factory=dict)

class Dataset(BaseModel):
    """
    Custom uploaded datasets metadata
    Collection name: "dataset"
    """
    name: str
    description: Optional[str] = None
    tags: List[str] = Field(default_factory=list)

# Existing example schemas retained for reference
class User(BaseModel):
    name: str = Field(..., description="Full name")
    email: str = Field(..., description="Email address")
    address: str = Field(..., description="Address")
    age: Optional[int] = Field(None, ge=0, le=120, description="Age in years")
    is_active: bool = Field(True, description="Whether user is active")

class Product(BaseModel):
    title: str = Field(..., description="Product title")
    description: Optional[str] = Field(None, description="Product description")
    price: float = Field(..., ge=0, description="Price in dollars")
    category: str = Field(..., description="Product category")
    in_stock: bool = Field(True, description="Whether product is in stock")
