from __future__ import annotations

import json
from pathlib import Path

import streamlit as st


st.set_page_config(
    page_title="Merchant Policy Studio",
    page_icon="⚙️",
    layout="wide",
)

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

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(
                circle at 80% 0%,
                #251907 0,
                transparent 25%
            ),
            #090908;
        color: #f5f0e8;
    }

    [data-testid="stMetric"] {
        background: #12110f;
        border: 1px solid #2a2823;
        padding: 16px;
        border-radius: 14px;
    }

    .policy-card {
        background: #12110f;
        border: 1px solid #2a2823;
        border-left: 3px solid #f5a623;
        border-radius: 14px;
        padding: 18px;
    }

    .stButton > button {
        background: #f5a623;
        color: #120e08;
        border: 0;
        border-radius: 10px;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def load_policy() -> dict:
    if not POLICY_FILE.exists():
        return DEFAULT_POLICY.copy()

    try:
        with POLICY_FILE.open(
            "r",
            encoding="utf-8",
        ) as file:
            return json.load(file)

    except (
        json.JSONDecodeError,
        OSError,
    ):
        return DEFAULT_POLICY.copy()


def save_policy(policy: dict) -> None:
    POLICY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with POLICY_FILE.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            policy,
            file,
            indent=2,
        )


policy = load_policy()

st.caption("RAZORREVIVE NEXUS")

st.title("⚙️ Merchant Policy Studio")

st.write(
    "Define exactly what the recovery agents may do "
    "autonomously and when human approval is required."
)

st.info(
    "These controls are read dynamically by the Safety "
    "Agent whenever a recovery decision is evaluated."
)

metric_1, metric_2, metric_3, metric_4 = (
    st.columns(4)
)

metric_1.metric(
    "Autonomous limit",
    (
        f"₹{policy[
            'maximum_autonomous_amount'
        ]:,.0f}"
    ),
)

metric_2.metric(
    "Maximum discount",
    (
        f"{policy[
            'maximum_discount_percentage'
        ]}%"
    ),
)

metric_3.metric(
    "Contact attempts",
    policy[
        "maximum_contact_attempts"
    ],
)

metric_4.metric(
    "Policy version",
    policy["policy_version"],
)

st.markdown("## Autonomous action boundaries")

left_column, right_column = st.columns(2)

with left_column:
    maximum_amount = st.number_input(
        "Maximum autonomous transaction value",
        min_value=1000,
        max_value=100000,
        value=int(
            policy[
                "maximum_autonomous_amount"
            ]
        ),
        step=1000,
    )

    maximum_discount = st.slider(
        "Maximum discount",
        min_value=0,
        max_value=25,
        value=int(
            policy[
                "maximum_discount_percentage"
            ]
        ),
        format="%d%%",
    )

    maximum_attempts = st.slider(
        "Maximum customer-contact attempts",
        min_value=1,
        max_value=6,
        value=int(
            policy[
                "maximum_contact_attempts"
            ]
        ),
    )

    cooldown_minutes = st.slider(
        "Minimum contact cooldown",
        min_value=0,
        max_value=1440,
        value=int(
            policy[
                "minimum_cooldown_minutes"
            ]
        ),
        step=15,
    )

with right_column:
    human_approval = st.toggle(
        "Require approval above value limit",
        value=bool(
            policy[
                "human_approval_enabled"
            ]
        ),
    )

    require_opt_out = st.toggle(
        "Require opt-out in communication",
        value=bool(
            policy[
                "require_customer_opt_out"
            ]
        ),
    )

    quiet_hours_enabled = st.toggle(
        "Enable customer quiet hours",
        value=bool(
            policy[
                "quiet_hours_enabled"
            ]
        ),
    )

    quiet_start = st.slider(
        "Quiet hours start",
        min_value=0,
        max_value=23,
        value=int(
            policy["quiet_hours_start"]
        ),
        format="%d:00",
    )

    quiet_end = st.slider(
        "Quiet hours end",
        min_value=0,
        max_value=23,
        value=int(
            policy["quiet_hours_end"]
        ),
        format="%d:00",
    )

st.markdown("## Communication and risk restrictions")

allowed_channels = st.multiselect(
    "Approved communication channels",
    [
        "WhatsApp",
        "Email",
        "In-App",
    ],
    default=policy["allowed_channels"],
)

blocked_reasons = st.multiselect(
    "Failure reasons requiring human handling",
    [
        "invoice_disputed",
        "card_blocked",
        "insufficient_balance",
        "approval_pending",
        "cash_flow_delay",
    ],
    default=policy[
        "blocked_failure_reasons"
    ],
)

save_column, reset_column = st.columns(2)

if save_column.button(
    "Save and activate policy",
    type="primary",
    use_container_width=True,
):
    updated_policy = {
        "policy_version":
            "RR-SAFETY-1.1",
        "maximum_autonomous_amount":
            maximum_amount,
        "maximum_discount_percentage":
            maximum_discount,
        "maximum_contact_attempts":
            maximum_attempts,
        "minimum_cooldown_minutes":
            cooldown_minutes,
        "human_approval_enabled":
            human_approval,
        "quiet_hours_enabled":
            quiet_hours_enabled,
        "quiet_hours_start":
            quiet_start,
        "quiet_hours_end":
            quiet_end,
        "require_customer_opt_out":
            require_opt_out,
        "allowed_channels":
            allowed_channels,
        "blocked_failure_reasons":
            blocked_reasons,
    }

    save_policy(updated_policy)

    st.success(
        "Merchant policy saved and activated. "
        "The Safety Agent will use it on its next decision."
    )

if reset_column.button(
    "Restore safe defaults",
    use_container_width=True,
):
    save_policy(DEFAULT_POLICY)

    st.success(
        "Default safety policy restored."
    )

    st.rerun()

st.markdown("## Active policy JSON")

st.json(load_policy())