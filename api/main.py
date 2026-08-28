from __future__ import annotations

import json

from fastapi import FastAPI
from fastapi import Header
from fastapi import HTTPException
from fastapi import Request

from services.webhook_service import WebhookService


app = FastAPI(
    title="RazorRevive Nexus API",
    description=(
        "Secure webhook and revenue-recovery API"
    ),
    version="1.0.0",
)

webhook_service = WebhookService()


@app.get("/")
def root() -> dict:
    return {
        "service": "RazorRevive Nexus API",
        "status": "operational",
        "mode": "test",
    }


@app.get("/health")
def health() -> dict:
    return {
        "status": "healthy",
        "webhook_security": "enabled",
        "idempotency": "enabled",
    }


@app.post("/webhooks/razorpay")
async def razorpay_webhook(
    request: Request,
    x_razorpay_signature: str = Header(
        default="",
    ),
) -> dict:
    raw_body = await request.body()

    signature_valid = (
        webhook_service.verify_signature(
            raw_body=raw_body,
            received_signature=(
                x_razorpay_signature
            ),
        )
    )

    if not signature_valid:
        raise HTTPException(
            status_code=401,
            detail=(
                "Invalid webhook signature. "
                "Event rejected."
            ),
        )

    try:
        payload = json.loads(raw_body)

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload.",
        )

    return webhook_service.process_event(
        payload
    )


@app.get("/webhooks/events")
def list_webhook_events() -> dict:
    events = webhook_service.list_events()

    return {
        "count": len(events),
        "events": events,
    }