from typing import Any

from agents.communication_agent import (
    CommunicationAgent,
)
from agents.strategy_agent import StrategyAgent
from services.audit_service import AuditService
from services.razorpay_service import RazorpayService


class RecoveryEngine:
    def __init__(self) -> None:
        self.strategy_agent = StrategyAgent()
        self.communication_agent = (
            CommunicationAgent()
        )
        self.razorpay_service = RazorpayService()
        self.audit_service = AuditService()

    def run_recovery(
        self,
        transaction_id: str,
        execute_test_payment: bool = False,
    ) -> dict[str, Any]:
        pipeline_steps = []

        decision = (
            self.strategy_agent
            .create_recovery_decision(
                transaction_id
            )
        )

        case = self.strategy_agent.get_transaction(
            transaction_id
        )

        pipeline_steps.append(
            {
                "agent": "Detection Agent",
                "status": "COMPLETED",
                "result": (
                    f"{case['event_type']} detected "
                    f"for ₹{float(case['amount']):,.2f}"
                ),
            }
        )

        pipeline_steps.append(
            {
                "agent": "Diagnosis Agent",
                "status": "COMPLETED",
                "result": decision["diagnosis"][
                    "diagnosis_category"
                ],
            }
        )

        pipeline_steps.append(
            {
                "agent": "Graph Agent",
                "status": "COMPLETED",
                "result": (
                    f"{decision['graph_evidence'][
                        'evidence_count'
                    ]} similar cases analysed"
                ),
            }
        )

        pipeline_steps.append(
            {
                "agent": "Strategy Agent",
                "status": "COMPLETED",
                "result": decision["final_action"],
            }
        )

        safety = decision["safety_evaluation"]

        pipeline_steps.append(
            {
                "agent": "Safety Agent",
                "status": "COMPLETED",
                "result": safety["decision"],
            }
        )

        payment_result: dict[str, Any] = {
            "success": False,
            "mode": "NOT_CREATED",
            "message": (
                "Payment Link was not created because "
                "the action requires review."
            ),
        }

        communication_result: dict[str, Any] = {
            "message_generated": False,
            "delivery_status": "NOT_CREATED",
        }

        if safety["decision"] == "APPROVED":
            payment_result = (
                self.razorpay_service
                .create_recovery_payment_link(
                    transaction_id=transaction_id,
                    amount=float(case["amount"]),
                    customer_name=str(
                        case["customer_name"]
                    ),
                    description=(
                        "RazorRevive recovery for "
                        f"{case['product_name']}"
                    ),
                    execute=execute_test_payment,
                )
            )

            pipeline_steps.append(
                {
                    "agent": "Razorpay Service",
                    "status": (
                        "COMPLETED"
                        if payment_result.get(
                            "success"
                        )
                        else "FAILED"
                    ),
                    "result": payment_result.get(
                        "mode",
                        "UNKNOWN",
                    ),
                }
            )

            if payment_result.get("success"):
                communication_result = (
                    self.communication_agent
                    .generate_message(
                        transaction_id,
                        payment_result["short_url"],
                    )
                )

                pipeline_steps.append(
                    {
                        "agent": (
                            "Communication Agent"
                        ),
                        "status": "COMPLETED",
                        "result": (
                            communication_result.get(
                                "delivery_status"
                            )
                        ),
                    }
                )

        else:
            pipeline_steps.append(
                {
                    "agent": "Recovery Engine",
                    "status": "STOPPED",
                    "result": (
                        "Safety policy prevented "
                        "autonomous execution"
                    ),
                }
            )

        case_id = (
            self.audit_service
            .create_or_update_case(
                decision=decision,
                payment_result=payment_result,
            )
        )

        self._write_audit_events(
            case_id=case_id,
            decision=decision,
            payment_result=payment_result,
            communication_result=(
                communication_result
            ),
        )

        audit_events = (
            self.audit_service.get_case_events(
                case_id
            )
        )

        return {
            "case_id": case_id,
            "transaction": case,
            "decision": decision,
            "payment": payment_result,
            "communication": communication_result,
            "pipeline_steps": pipeline_steps,
            "audit_events": audit_events,
            "execution_mode": (
                "RAZORPAY_TEST"
                if execute_test_payment
                else "SIMULATION"
            ),
        }

    def _write_audit_events(
        self,
        case_id: str,
        decision: dict[str, Any],
        payment_result: dict[str, Any],
        communication_result: dict[str, Any],
    ) -> None:
        self.audit_service.record_event(
            case_id=case_id,
            agent_name="Detection Agent",
            action="DETECT_REVENUE_RISK",
            decision="DETECTED",
            explanation=(
                f"{decision['event_type']} detected "
                f"for transaction "
                f"{decision['transaction_id']}."
            ),
        )

        self.audit_service.record_event(
            case_id=case_id,
            agent_name="Diagnosis Agent",
            action="CLASSIFY_FAILURE",
            decision=decision["diagnosis"][
                "diagnosis_category"
            ],
            explanation=(
                "Failure reason classified with "
                f"{decision['diagnosis'][
                    'diagnosis_confidence'
                ]:.0%} confidence."
            ),
        )

        self.audit_service.record_event(
            case_id=case_id,
            agent_name="Graph Agent",
            action="RETRIEVE_SIMILAR_CASES",
            decision=decision["graph_evidence"][
                "strategy"
            ],
            explanation=decision[
                "graph_evidence"
            ]["explanation"],
            metadata=decision["graph_evidence"],
        )

        safety = decision["safety_evaluation"]

        self.audit_service.record_event(
            case_id=case_id,
            agent_name="Safety Agent",
            action="VALIDATE_INTERVENTION",
            decision=safety["decision"],
            explanation=(
                "Action checked against amount, "
                "discount, cooldown and attempt limits."
            ),
            metadata=safety,
            policy_version=safety[
                "policy_version"
            ],
        )

        if payment_result.get("success"):
            self.audit_service.record_event(
                case_id=case_id,
                agent_name="Razorpay Service",
                action="CREATE_PAYMENT_LINK",
                decision="CREATED",
                explanation=(
                    "A recovery Payment Link was "
                    f"created in {payment_result['mode']}."
                ),
                metadata={
                    "payment_link_id":
                        payment_result.get(
                            "payment_link_id"
                        ),
                    "mode": payment_result.get(
                        "mode"
                    ),
                },
            )

        if communication_result.get(
            "message_generated"
        ):
            self.audit_service.record_event(
                case_id=case_id,
                agent_name="Communication Agent",
                action="GENERATE_MESSAGE",
                decision="READY",
                explanation=(
                    "A policy-compliant recovery "
                    "message was generated."
                ),
                metadata={
                    "channel":
                        communication_result.get(
                            "channel"
                        ),
                    "language":
                        communication_result.get(
                            "language"
                        ),
                },
            )


if __name__ == "__main__":
    engine = RecoveryEngine()

    result = engine.run_recovery(
        transaction_id="txn_sim_00756",
        execute_test_payment=False,
    )

    print("\nRazorRevive Recovery Control Room")
    print("-" * 60)
    print(f"Case ID: {result['case_id']}")
    print(
        "Execution mode: "
        f"{result['execution_mode']}"
    )

    for step in result["pipeline_steps"]:
        print(
            f"{step['agent']}: "
            f"{step['status']} — "
            f"{step['result']}"
        )

    print(
        "\nFinal action: "
        f"{result['decision']['final_action']}"
    )

    print(
        "Payment mode: "
        f"{result['payment']['mode']}"
    )

    print(
        "Audit events: "
        f"{len(result['audit_events'])}"
    )