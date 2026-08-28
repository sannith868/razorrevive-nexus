from __future__ import annotations

import hashlib
import hmac
import json
import os
import uuid

from dotenv import load_dotenv

from agents.safety_agent import SafetyAgent
from agents.strategy_agent import StrategyAgent
from services.graph_service import RecoveryGraphService
from services.razorpay_service import RazorpayService
from services.recovery_engine import RecoveryEngine
from services.webhook_service import WebhookService


load_dotenv()


def create_case(
    amount: float = 5000,
    attempts: int = 0,
    failure_reason: str = "network_error",
) -> dict:
    return {
        "transaction_id": "txn_test_policy",
        "amount": amount,
        "previous_recovery_attempts": attempts,
        "failure_reason": failure_reason,
    }


def create_action(
    discount: int = 0,
    delay: int = 30,
    channel: str = "WhatsApp",
) -> dict:
    return {
        "discount_percentage": discount,
        "delay_minutes": delay,
        "channel": channel,
    }


def test_graph_contains_expected_scale() -> None:
    graph_service = RecoveryGraphService()
    graph_service.build_graph()

    summary = graph_service.get_summary()

    assert summary["transactions"] == 1000
    assert summary["customers"] > 300
    assert summary["total_nodes"] > 1300
    assert summary["total_relationships"] == 6000


def test_graph_retrieves_similar_cases() -> None:
    graph_service = RecoveryGraphService()
    graph_service.build_graph()

    similar_cases = (
        graph_service.find_similar_cases(
            "txn_sim_00001",
            limit=25,
        )
    )

    assert len(similar_cases) == 25

    assert all(
        "similarity_score" in case
        for case in similar_cases
    )


def test_strategy_is_explainable() -> None:
    strategy_agent = StrategyAgent()

    decision = (
        strategy_agent
        .create_recovery_decision(
            "txn_sim_00756"
        )
    )

    assert decision["graph_evidence"][
        "evidence_count"
    ] > 0

    assert decision[
        "decision_confidence"
    ] > 0

    assert decision[
        "decision_explanation"
    ]

    assert decision["final_action"]


def test_safe_case_is_approved() -> None:
    safety_agent = SafetyAgent()

    result = safety_agent.evaluate(
        case=create_case(
            amount=5000,
            attempts=0,
        ),
        proposed_action=create_action(),
    )

    assert result["decision"] == "APPROVED"
    assert result["approved"] is True
    assert result["violations"] == []


def test_high_value_case_requires_approval() -> None:
    safety_agent = SafetyAgent()

    result = safety_agent.evaluate(
        case=create_case(
            amount=50000,
            attempts=0,
        ),
        proposed_action=create_action(),
    )

    assert result["decision"] == (
        "HUMAN_APPROVAL_REQUIRED"
    )

    assert (
        result["requires_human_approval"]
        is True
    )


def test_sensitive_case_is_blocked() -> None:
    safety_agent = SafetyAgent()

    result = safety_agent.evaluate(
        case=create_case(
            amount=5000,
            attempts=0,
            failure_reason=(
                "invoice_disputed"
            ),
        ),
        proposed_action=create_action(),
    )

    assert result["decision"] == "BLOCKED"

    assert (
        "sensitive_case_requires_human"
        in result["violations"]
    )


def test_maximum_attempts_are_blocked() -> None:
    safety_agent = SafetyAgent()

    result = safety_agent.evaluate(
        case=create_case(
            amount=5000,
            attempts=3,
        ),
        proposed_action=create_action(),
    )

    assert result["decision"] == "BLOCKED"

    assert (
        "maximum_attempts_reached"
        in result["violations"]
    )


def test_discount_limit_is_enforced() -> None:
    safety_agent = SafetyAgent()

    result = safety_agent.evaluate(
        case=create_case(),
        proposed_action=create_action(
            discount=20
        ),
    )

    assert result["decision"] == "BLOCKED"

    assert (
        "discount_limit_exceeded"
        in result["violations"]
    )


def test_payment_link_defaults_to_simulation() -> None:
    razorpay_service = RazorpayService()

    result = (
        razorpay_service
        .create_recovery_payment_link(
            transaction_id="txn_test_link",
            amount=999,
            customer_name="Test Customer",
            description=(
                "Automated simulation test"
            ),
            execute=False,
        )
    )

    assert result["success"] is True
    assert result["mode"] == "SIMULATION"

    assert result["payment_link_id"].startswith(
        "plink_sim_"
    )


def test_invalid_webhook_signature_is_rejected() -> None:
    webhook_service = WebhookService()

    payload = b'{"event":"payment.failed"}'

    result = webhook_service.verify_signature(
        raw_body=payload,
        received_signature=(
            "forged_invalid_signature"
        ),
    )

    assert result is False


def test_valid_webhook_and_duplicate_protection() -> None:
    secret = os.getenv(
        "RAZORPAY_WEBHOOK_SECRET",
        "",
    )

    assert secret

    webhook_service = WebhookService()

    event_id = (
        "event_test_"
        + uuid.uuid4().hex
    )

    payload = {
        "id": event_id,
        "event": "payment_link.paid",
        "payload": {
            "payment": {
                "entity": {
                    "id": "pay_test",
                    "amount": 99900,
                }
            },
            "payment_link": {
                "entity": {
                    "id": "plink_test",
                }
            },
        },
    }

    raw_body = json.dumps(
        payload,
        separators=(",", ":"),
    ).encode("utf-8")

    signature = hmac.new(
        secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    assert webhook_service.verify_signature(
        raw_body=raw_body,
        received_signature=signature,
    )

    first_result = (
        webhook_service.process_event(
            payload
        )
    )

    duplicate_result = (
        webhook_service.process_event(
            payload
        )
    )

    assert first_result["status"] == (
        "PAYMENT_LINK_PAID"
    )

    assert duplicate_result["status"] == (
        "DUPLICATE_IGNORED"
    )


def test_complete_recovery_pipeline() -> None:
    recovery_engine = RecoveryEngine()

    result = recovery_engine.run_recovery(
        transaction_id="txn_sim_00756",
        execute_test_payment=False,
    )

    assert result["case_id"].startswith(
        "RR-"
    )

    assert len(
        result["pipeline_steps"]
    ) >= 5

    assert result["decision"][
        "graph_evidence"
    ]["evidence_count"] > 0

    assert result["audit_events"]