from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app.detector import train_model, predict_risk
from app.storage import (
    init_db,
    save_event,
    list_events,
    get_event
)

app = FastAPI(
    title="FraudShield AI",
    description="Financial Fraud Risk Detection Platform",
    version="1.0.0"
)


@app.on_event("startup")
def startup():

    init_db()
    train_model()


class Event(BaseModel):

    login_hour: int = Field(ge=0, le=23)

    failed_logins_24h: int = Field(ge=0, le=100)

    new_device: int = Field(ge=0, le=1)

    new_location: int = Field(ge=0, le=1)

    transaction_amount: float = Field(ge=0, le=1000000)

    transactions_last_hour: int = Field(ge=0, le=500)

    account_age_days: int = Field(ge=0, le=50000)


@app.get("/", response_class=HTMLResponse)
def home():

    return """
    <html>
    <head>
    <title>FraudShield AI</title>
    </head>

    <body>

    <h1>FraudShield AI</h1>

    <p>Financial Fraud Detection System</p>

    <p>Open API documentation to test the backend:</p>

    <a href="/docs">Open Swagger API</a>

    </body>
    </html>
    """


@app.post("/api/analyse")
def analyse(event: Event):

    result = predict_risk(event.model_dump())

    event_id = save_event(
        event.model_dump(),
        result
    )

    result["event_id"] = event_id

    return result


@app.get("/api/events")
def events():

    return list_events()


@app.get("/api/events/{event_id}")
def event_detail(event_id: int):

    result = get_event(event_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return result


@app.get("/health")
def health():

    return {
        "status": "ok",
        "model": "trained"
    }
