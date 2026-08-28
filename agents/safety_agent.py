from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parent.parent

POLICY_FILE = (
    PROJECT_ROOT
    / "config"
    / "merchant_policy.json"
)

DEFAULT_POLICY = {
    "policy_version": "RR-SAFETY-1.0",
    "maximum_autonomous_amount": 20000,
    "maximum_discount_percentage": 5,
    "maximum_contact_attempts": 3,
    "minimum_cooldown_minutes": 30,
    "human_approval_enabled": True,
    "quiet_hours_enabled": False,
    "quiet_hours_start": 22,
    "quiet_hours_end": 8,
    "require_customer_opt_out": True,
    "allowed_channels": [
        "WhatsApp",
        "Email",
        "In-App",
    ],
    "blocked_failure_reasons": [
        "invoice_disputed",
        "card_blocked",
    ],
}


class SafetyAgent:
    def load_policy(self) -> dict[str, Any]:
        if not POLICY_FILE.exists():
            POLICY_FILE.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            self.save_policy(
                DEFAULT_POLICY
            )

            return DEFAULT_POLICY.copy()

        try:
            with POLICY_FILE.open(
                "r",
                encoding="utf-8",
            ) as policy_file:
                return json.load(policy_file)

        except (
            json.JSONDecodeError,
            OSError,
        ):
            return DEFAULT_POLICY.copy()

    @staticmethod
    def save_policy(
        policy: dict[str, Any],
    ) -> None:
        POLICY_FILE.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with POLICY_FILE.open(
            "w",
            encoding="utf-8",
        ) as policy_file:
            json.dump(
                policy,
                policy_file,
                indent=2,
            )

    @staticmethod
    def is_quiet_hour(
        current_hour: int,
        start_hour: int,
        end_hour: int,
    ) -> bool:
        if start_hour == end_hour:
            return False

        if start_hour < end_hour:
            return (
                start_hour
                <= current_hour
                < end_hour
            )

        return (
            current_hour >= start_hour
            or current_hour < end_hour
        )

    def evaluate(
        self,
        case: dict[str, Any],
        proposed_action: dict[str, Any],
    ) -> dict[str, Any]:
        policy = self.load_policy()

        violations: list[str] = []
        warnings: list[str] = []

        amount = float(
            case.get("amount", 0)
        )

        attempts = int(
            case.get(
                "previous_recovery_attempts",
                0,
            )
        )

        discount = int(
            proposed_action.get(
                "discount_percentage",
                0,
            )
        )

        delay = int(
            proposed_action.get(
                "delay_minutes",
                0,
            )
        )

        channel = proposed_action.get(
            "channel",
            "",
        )

        failure_reason = case.get(
            "failure_reason",
            "",
        )

        maximum_attempts = int(
            policy[
                "maximum_contact_attempts"
            ]
        )

        maximum_discount = int(
            policy[
                "maximum_discount_percentage"
            ]
        )

        minimum_cooldown = int(
            policy[
                "minimum_cooldown_minutes"
            ]
        )

        maximum_amount = float(
            policy[
                "maximum_autonomous_amount"
            ]
        )

        if attempts >= maximum_attempts:
            violations.append(
                "maximum_attempts_reached"
            )

        if discount > maximum_discount:
            violations.append(
                "discount_limit_exceeded"
            )

        if (
            failure_reason
            in policy[
                "blocked_failure_reasons"
            ]
        ):
            violations.append(
                "sensitive_case_requires_human"
            )

        if (
            channel
            not in policy["allowed_channels"]
        ):
            violations.append(
                "communication_channel_not_allowed"
            )

        if delay < minimum_cooldown:
            warnings.append(
                "cooldown_increased_to_policy_minimum"
            )

            delay = minimum_cooldown

        quiet_hours_active = False

        if policy["quiet_hours_enabled"]:
            quiet_hours_active = (
                self.is_quiet_hour(
                    current_hour=datetime.now().hour,
                    start_hour=int(
                        policy[
                            "quiet_hours_start"
                        ]
                    ),
                    end_hour=int(
                        policy[
                            "quiet_hours_end"
                        ]
                    ),
                )
            )

            if quiet_hours_active:
                violations.append(
                    "quiet_hours_active"
                )

        amount_requires_approval = (
            amount >= maximum_amount
            and policy[
                "human_approval_enabled"
            ]
        )

        requires_human_approval = (
            amount_requires_approval
            or bool(violations)
        )

        if violations:
            decision = "BLOCKED"

        elif requires_human_approval:
            decision = (
                "HUMAN_APPROVAL_REQUIRED"
            )

        else:
            decision = "APPROVED"

        return {
            "transaction_id": case.get(
                "transaction_id"
            ),
            "approved": (
                decision == "APPROVED"
            ),
            "decision": decision,
            "requires_human_approval": (
                requires_human_approval
            ),
            "safe_delay_minutes": delay,
            "approved_discount_percentage": min(
                discount,
                maximum_discount,
            ),
            "violations": violations,
            "warnings": warnings,
            "quiet_hours_active":
                quiet_hours_active,
            "policy_version": policy[
                "policy_version"
            ],
            "policy_snapshot": policy,
            "explanation": (
                self.create_explanation(
                    decision=decision,
                    violations=violations,
                    amount_requires_approval=(
                        amount_requires_approval
                    ),
                )
            ),
        }

    @staticmethod
    def create_explanation(
        decision: str,
        violations: list[str],
        amount_requires_approval: bool,
    ) -> str:
        if decision == "APPROVED":
            return (
                "The action is within the merchant's "
                "amount, discount, cooldown, attempt and "
                "communication-channel limits."
            )

        if amount_requires_approval:
            return (
                "The transaction exceeds the merchant's "
                "autonomous-value threshold and requires "
                "human approval."
            )

        return (
            "The action was blocked because: "
            + ", ".join(violations)
        )