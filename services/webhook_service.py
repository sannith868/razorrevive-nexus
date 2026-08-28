from __future__ import annotations

import hashlib
import hmac
import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from dotenv import load_dotenv


load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent

WEBHOOK_DATABASE = (
    PROJECT_ROOT / "webhook_events.db"
)


class WebhookService:
    def __init__(self) -> None:
        self.webhook_secret = os.getenv(
            "RAZORPAY_WEBHOOK_SECRET",
            "",
        )

        self.initialize_database()

    def initialize_database(self) -> None:
        with sqlite3.connect(
            WEBHOOK_DATABASE
        ) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS webhook_events (
                    event_id TEXT PRIMARY KEY,
                    event_type TEXT NOT NULL,
                    payment_id TEXT,
                    payment_link_id TEXT,
                    amount REAL DEFAULT 0,
                    status TEXT NOT NULL,
                    received_at TEXT NOT NULL,
                    payload TEXT NOT NULL
                )
                """
            )

            connection.commit()

    def verify_signature(
        self,
        raw_body: bytes,
        received_signature: str,
    ) -> bool:
        if not self.webhook_secret:
            return False

        expected_signature = hmac.new(
            self.webhook_secret.encode("utf-8"),
            raw_body,
            hashlib.sha256,
        ).hexdigest()

        return hmac.compare_digest(
            expected_signature,
            received_signature,
        )

    def event_exists(
        self,
        event_id: str,
    ) -> bool:
        with sqlite3.connect(
            WEBHOOK_DATABASE
        ) as connection:
            result = connection.execute(
                """
                SELECT event_id
                FROM webhook_events
                WHERE event_id = ?
                """,
                (event_id,),
            ).fetchone()

        return result is not None

    def process_event(
        self,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        event_id = payload.get(
            "id",
            hashlib.sha256(
                json.dumps(
                    payload,
                    sort_keys=True,
                ).encode("utf-8")
            ).hexdigest()[:24],
        )

        event_type = payload.get(
            "event",
            "unknown",
        )

        if self.event_exists(event_id):
            return {
                "success": True,
                "status": "DUPLICATE_IGNORED",
                "event_id": event_id,
                "event_type": event_type,
                "message": (
                    "The webhook was already processed. "
                    "No duplicate action was executed."
                ),
            }

        payment_entity = (
            payload.get("payload", {})
            .get("payment", {})
            .get("entity", {})
        )

        payment_link_entity = (
            payload.get("payload", {})
            .get("payment_link", {})
            .get("entity", {})
        )

        payment_id = payment_entity.get("id")

        payment_link_id = (
            payment_link_entity.get("id")
        )

        amount_paise = payment_entity.get(
            "amount",
            0,
        )

        amount_rupees = amount_paise / 100

        status = self.determine_status(
            event_type
        )

        with sqlite3.connect(
            WEBHOOK_DATABASE
        ) as connection:
            connection.execute(
                """
                INSERT INTO webhook_events (
                    event_id,
                    event_type,
                    payment_id,
                    payment_link_id,
                    amount,
                    status,
                    received_at,
                    payload
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event_id,
                    event_type,
                    payment_id,
                    payment_link_id,
                    amount_rupees,
                    status,
                    datetime.utcnow().isoformat(),
                    json.dumps(
                        payload,
                        default=str,
                    ),
                ),
            )

            connection.commit()

        return {
            "success": True,
            "status": status,
            "event_id": event_id,
            "event_type": event_type,
            "payment_id": payment_id,
            "payment_link_id": payment_link_id,
            "amount": amount_rupees,
            "message": self.status_message(
                status
            ),
        }

    @staticmethod
    def determine_status(
        event_type: str,
    ) -> str:
        status_mapping = {
            "payment.captured":
                "PAYMENT_RECOVERED",
            "payment.failed":
                "PAYMENT_FAILED",
            "payment_link.paid":
                "PAYMENT_LINK_PAID",
            "payment_link.cancelled":
                "PAYMENT_LINK_CANCELLED",
        }

        return status_mapping.get(
            event_type,
            "EVENT_RECORDED",
        )

    @staticmethod
    def status_message(
        status: str,
    ) -> str:
        messages = {
            "PAYMENT_RECOVERED": (
                "Payment recovered. All future "
                "recovery communication must stop."
            ),
            "PAYMENT_LINK_PAID": (
                "Payment Link completed. Recovery case "
                "should be marked as recovered."
            ),
            "PAYMENT_FAILED": (
                "Payment failed. The case may be "
                "re-evaluated after the cooldown."
            ),
            "PAYMENT_LINK_CANCELLED": (
                "Payment Link was cancelled. No further "
                "automatic attempt should be made."
            ),
            "EVENT_RECORDED": (
                "Webhook event recorded for review."
            ),
        }

        return messages[status]

    def list_events(self) -> list[dict]:
        with sqlite3.connect(
            WEBHOOK_DATABASE
        ) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                """
                SELECT *
                FROM webhook_events
                ORDER BY received_at DESC
                LIMIT 100
                """
            ).fetchall()

        return [
            dict(row)
            for row in rows
        ]