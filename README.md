# AI Cafe Assistant

Automated order processing service using GigaChat LLM to extract structured data from voice transcriptions.

## Overview

AI Cafe Assistant converts unstructured order transcriptions into structured JSON format and manages order workflow between customers and administrators.

**Key Features:**
- LLM-powered order parsing via GigaChat with LangChain
- Dual API architecture (Client + Admin)
- Automatic retry logic for robust parsing
- Auto-fill delivery time (current time + 30 min if not specified)
- Race condition protection with pessimistic locking
- SQLite database for order storage

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Configuration

Configure GigaChat credentials in `.env`:

```env
GIGACHAT_AUTH_URL=your_oauth_url
GIGACHAT_SCOPE=GIGACHAT_API_CORP
GIGACHAT_CREDENTIALS=your_credentials
GIGACHAT_MODEL=GigaChat-2-Max
```

### Running

Start Client API (port 8000):
```bash
uvicorn app.main:app --port 8000
```

Start Admin API (port 8001):
```bash
uvicorn app.admin:app --port 8001
```

## API Endpoints

### Client API (port 8000)

#### POST `/order`
Creates an order from transcription text.

**Request (with delivery time):**
```json
{
  "transcription": "Меня зовут Иван Петров, телефон +7-999-123-45-67. Хочу пиццу на 25 декабря в 18:00. Адрес: ул. Ленина, 5."
}
```

**Request (without delivery time - auto-filled):**
```json
{
  "transcription": "Меня зовут Иван Петров, телефон +7-999-123-45-67. Хочу пиццу. Адрес: ул. Ленина, 5."
}
```

**Response:**
```json
{
  "id": 1,
  "customer_name": "Иван Петров",
  "customer_phone": "+7-999-123-45-67",
  "event_date": "2025-12-25T18:00:00",
  "address": "ул. Ленина, 5",
  "items": "[\"пицца\"]",
  "is_completed": false,
  "created_at": "2025-11-19T10:30:00"
}
```

**Note:** If delivery time is not specified in transcription, the system automatically sets it to current time + 30 minutes.

### Admin API (port 8001)

#### GET `/next-order`
Retrieves and marks as completed the next pending order. Uses pessimistic locking to prevent race conditions when multiple admins request orders simultaneously.

**Response:** Order object or `null` if no pending orders.

**Concurrency:** Safe for parallel requests from multiple admins.

## Architecture

```
├── app/
│   ├── main.py           # Client API
│   ├── admin.py          # Admin API
│   ├── gigachat_client.py # LLM integration
│   ├── database.py       # Database layer
│   └── models.py         # Data models
├── .env                  # Configuration
└── requirements.txt      # Dependencies
```

## Technology Stack

- **FastAPI** - Web framework
- **SQLAlchemy** - ORM
- **LangChain** - LLM integration framework
- **GigaChat** - LLM provider
- **Pydantic** - Data validation
- **SQLite** - Database

## License

MIT
