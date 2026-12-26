# models.py – DATA SHAPES for the API (Pydantic).
# A field type is a validation rule: if data does not fit, FastAPI answers 422 with the reason.
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class Customer(BaseModel):
    """A customer, as stored in the customers table."""
    customer_id: str
    customer_name: str
    segment: str


class OrderIn(BaseModel):
    """What the app sends to POST /api/orders: a new order from the sales rep."""
    customer_id: str = Field(min_length=1, examples=["SM-20320"])
    order_date: date = Field(examples=["2017-12-30"])          # 'YYYY-MM-DD'; '30.12.2017' -> 422
    region: Literal["Central", "East", "South", "West"]
    category: Literal["Furniture", "Office Supplies", "Technology"]
    sub_category: str = Field(min_length=1, max_length=50, examples=["Chairs"])
    sales: float = Field(gt=0, examples=[450.0])              # gt = greater than: > 0
    quantity: int = Field(gt=0, examples=[3])
    discount: float = Field(default=0, ge=0, le=1)          # share of 1: 0.2 = 20 %
    profit: float | None = None                                 # the rep may not know the profit yet


class Order(BaseModel):
    """What the server returns: an order line + customer name (JOIN) + derived columns."""
    row_id: int
    order_id: str
    order_date: str
    customer_id: str
    customer_name: str
    region: str
    category: str
    sub_category: str
    sales: float
    quantity: int
    discount: float
    profit: float | None
    discount_band: str
    margin_pct: float | None
    source: str


class LossIn(BaseModel):
    """What the app sends to POST /api/predict/loss: an order line BEFORE it is saved."""
    category: Literal["Furniture", "Office Supplies", "Technology"]
    sub_category: str = Field(min_length=1, max_length=50, examples=["Chairs"])
    sales: float = Field(gt=0, examples=[450.0])
    discount: float = Field(default=0, ge=0, le=1, examples=[0.3])   # 0…1 (0.3 = 30 %)


class RiskStep(BaseModel):
    """Risk of the same line at one discount level – used for the risk curve."""
    discount: float
    risk: float


class LossOut(BaseModel):
    """Model answer."""
    risk: float                      # risk score 0…1
    warning: bool                    # True – a loss is likely
    threshold: float                 # risk at or above this value raises a warning
    safe_discount: float | None      # largest discount without a warning; None – none is safe
    steps: list[RiskStep]            # risk at 0, 10, 15, 20, 30, 40, 50 % discount
    recall: float                    # share of loss-making lines the model caught in testing
