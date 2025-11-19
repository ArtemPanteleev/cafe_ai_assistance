from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db, init_db, Order
from app.models import TranscriptionRequest, OrderResponse
from app.gigachat_client import parse_transcription
import json

app = FastAPI(title="AI Cafe Assistant - Client API")


@app.on_event("startup")
def startup_event():
    init_db()


@app.post("/order", response_model=OrderResponse)
def create_order(request: TranscriptionRequest, db: Session = Depends(get_db)):
    """
    Принимает транскрипцию заказа, парсит её через GigaChat и сохраняет в БД.
    """
    try:
        order_data = parse_transcription(request.transcription)

        new_order = Order(
            customer_name=order_data.customer.name,
            customer_phone=order_data.customer.phone,
            event_date=order_data.event_date,
            address=order_data.address,
            items=json.dumps(order_data.items, ensure_ascii=False),
            is_completed=False
        )

        db.add(new_order)
        db.commit()
        db.refresh(new_order)

        return new_order

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@app.get("/")
def root():
    return {"message": "AI Cafe Assistant - Client API"}
