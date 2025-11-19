from pydantic import BaseModel
from datetime import datetime
from typing import List


class Customer(BaseModel):
    name: str
    phone: str


class OrderData(BaseModel):
    type: str
    customer: Customer
    event_date: datetime
    address: str
    items: List[str]


class TranscriptionRequest(BaseModel):
    transcription: str


class OrderResponse(BaseModel):
    id: int
    customer_name: str
    customer_phone: str
    event_date: datetime
    address: str
    items: str
    is_completed: bool
    created_at: datetime

    class Config:
        from_attributes = True
