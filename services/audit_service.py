import json
import uuid
from typing import Any

from models.database import SessionLocal
from models.database import create_database
from models.recovery_case import AuditEvent
from models.recovery_case import RecoveryCase


class AuditService:
    def __init__(self) -> None:
        create_database()

    def create_or_update_case(
        self,
        decision: dict[str, Any],
        payment_result: dict[str, Any] | None = None,
    ) -> str:
        database = SessionLocal()

        try:
            transaction_id = decision["transaction_id"]

            existing_case = (
                database.query(RecoveryCase)
                .filter(
                    RecoveryCase.transaction_id
                    == transaction_id
                )
                .first()
            )

            payment_result = payment_result or {}

            if existing_case:
                existing_case.recommended_strategy = (
                    decision["final_action"]
                )

                existing_case.decision_confidence = (
                    decision["decision_confidence"]
                )

                existing_case.safety_status = (
                    decision["safety_evaluation"][
                        "decision"
                    ]
                )

                existing_case.payment_link_id = (
                    payment_result.get(
                        "payment_link_id"
                    )
                )

                existing_case.payment_link_url = (
                    payment_result.get("short_url")
                )

                existing_case.status = (
                    "LINK_CREATED"
                    if payment_result.get("success")
                    else decision[
                        "safety_evaluation"
                    ]["decision"]
                )

                case_id = existing_case.case_id

            else:
                case_id = (
                    f"RR-{uuid.uuid4().hex[:10].upper()}"
                )

                recovery_case = RecoveryCase(
                    case_id=case_id,
                    transaction_id=transaction_id,
                    customer_id=decision["customer_id"],
                    amount=decision["amount"],
                    event_type=decision["event_type"],
                    failure_reason=decision[
                        "failure_reason"
                    ],
                    recommended_strategy=decision[
                        "final_action"
                    ],
                    decision_confidence=decision[
                        "decision_confidence"
                    ],
                    safety_status=decision[
                        "safety_evaluation"
                    ]["decision"],
                    payment_link_id=payment_result.get(
                        "payment_link_id"
                    ),
                    payment_link_url=payment_result.get(
                        "short_url"
                    ),
                    status=(
                        "LINK_CREATED"
                        if payment_result.get("success")
                        else decision[
                            "safety_evaluation"
                        ]["decision"]
                    ),
                )

                database.add(recovery_case)

            database.commit()

            return case_id

        finally:
            database.close()

    def record_event(
        self,
        case_id: str,
        agent_name: str,
        action: str,
        decision: str,
        explanation: str,
        metadata: dict[str, Any] | None = None,
        policy_version: str | None = None,
    ) -> str:
        database = SessionLocal()

        try:
            event_id = (
                f"EVT-{uuid.uuid4().hex[:12].upper()}"
            )

            event = AuditEvent(
                event_id=event_id,
                case_id=case_id,
                agent_name=agent_name,
                action=action,
                decision=decision,
                explanation=explanation,
                event_metadata=json.dumps(
                    metadata or {},
                    default=str,
                ),
                policy_version=policy_version,
            )

            database.add(event)
            database.commit()

            return event_id

        finally:
            database.close()

    def get_case_events(
        self,
        case_id: str,
    ) -> list[dict[str, Any]]:
        database = SessionLocal()

        try:
            events = (
                database.query(AuditEvent)
                .filter(
                    AuditEvent.case_id == case_id
                )
                .order_by(AuditEvent.timestamp)
                .all()
            )

            return [
                {
                    "event_id": event.event_id,
                    "agent_name": event.agent_name,
                    "action": event.action,
                    "decision": event.decision,
                    "explanation": event.explanation,
                    "policy_version": (
                        event.policy_version
                    ),
                    "timestamp": event.timestamp,
                }
                for event in events
            ]

        finally:
            database.close()