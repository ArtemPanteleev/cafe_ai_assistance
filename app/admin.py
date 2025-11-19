from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db, init_db, Order
from app.models import OrderResponse
from typing import Optional

app = FastAPI(title="AI Cafe Assistant - Admin API")


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/next-order", response_model=Optional[OrderResponse])
def get_next_order(db: Session = Depends(get_db)):
    """
    Получает следующий невыполненный заказ.
    При получении заказа автоматически помечает его как выполненный.
    Использует pessimistic locking для предотвращения race conditions.
    """
    order = db.query(Order).filter(Order.is_completed == False).with_for_update().first()

    if not order:
        return None

    order.is_completed = True
    db.commit()
    db.refresh(order)

    return order


@app.get("/")
def root():
    return {"message": "AI Cafe Assistant - Admin API"}
