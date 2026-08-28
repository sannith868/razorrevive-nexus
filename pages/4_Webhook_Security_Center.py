from __future__ import annotations

import hashlib
import hmac
import json
import os
import uuid

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from services.webhook_service import WebhookService


load_dotenv()

st.set_page_config(
    page_title="Webhook Security Center",
    page_icon="🛡️",
    layout="wide",
)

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

    .security-card {
        background:
            linear-gradient(
                145deg,
                #171512,
                #100f0d
            );
        border: 1px solid #2a2823;
        border-radius: 15px;
        padding: 18px;
        margin-bottom: 12px;
    }

    .success-card {
        border-left: 3px solid #58d68d;
    }

    .blocked-card {
        border-left: 3px solid #ff6b6b;
    }

    .duplicate-card {
        border-left: 3px solid #f5a623;
    }

    .eyebrow {
        color: #f5a623;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.13em;
        text-transform: uppercase;
    }

    .muted {
        color: #99948b;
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


def render_html(content: str) -> None:
    cleaned = "\n".join(
        line.strip()
        for line in content.splitlines()
        if line.strip()
    )

    st.markdown(
        cleaned,
        unsafe_allow_html=True,
    )


@st.cache_resource
def load_webhook_service() -> WebhookService:
    return WebhookService()


def create_demo_payload() -> dict:
    return {
        "id": (
            "event_security_demo_"
            + uuid.uuid4().hex[:12]
        ),
        "event": "payment_link.paid",
        "payload": {
            "payment": {
                "entity": {
                    "id": (
                        "pay_demo_"
                        + uuid.uuid4().hex[:10]
                    ),
                    "amount": 1590337,
                    "currency": "INR",
                    "status": "captured",
                }
            },
            "payment_link": {
                "entity": {
                    "id": (
                        "plink_demo_"
                        + uuid.uuid4().hex[:10]
                    ),
                    "status": "paid",
                }
            },
        },
    }


webhook_service = load_webhook_service()

webhook_secret = os.getenv(
    "RAZORPAY_WEBHOOK_SECRET",
    "",
)

st.caption("RAZORREVIVE NEXUS")

st.title("🛡️ Webhook Security Center")

st.write(
    "Verify payment events, reject forged requests "
    "and prevent duplicate recovery actions."
)

if not webhook_secret:
    st.error(
        "RAZORPAY_WEBHOOK_SECRET is missing from .env."
    )

    st.stop()

events = webhook_service.list_events()

metric_1, metric_2, metric_3, metric_4 = (
    st.columns(4)
)

metric_1.metric(
    "Stored webhook events",
    f"{len(events):,}",
)

metric_2.metric(
    "Signature algorithm",
    "HMAC-SHA256",
)

metric_3.metric(
    "Duplicate protection",
    "Enabled",
)

metric_4.metric(
    "Environment",
    "Test Mode",
)

st.markdown("## Security demonstration")

st.info(
    "This demonstration sends one forged signature, "
    "one correctly signed payment event and the same "
    "valid event a second time."
)

if st.button(
    "Run webhook security demonstration",
    type="primary",
    use_container_width=True,
):
    payload = create_demo_payload()

    raw_body = json.dumps(
        payload,
        separators=(",", ":"),
    ).encode("utf-8")

    valid_signature = hmac.new(
        webhook_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    invalid_signature_result = (
        webhook_service.verify_signature(
            raw_body=raw_body,
            received_signature=(
                "forged_invalid_signature"
            ),
        )
    )

    valid_signature_result = (
        webhook_service.verify_signature(
            raw_body=raw_body,
            received_signature=valid_signature,
        )
    )

    valid_processing_result = None
    duplicate_processing_result = None

    if valid_signature_result:
        valid_processing_result = (
            webhook_service.process_event(
                payload
            )
        )

        duplicate_processing_result = (
            webhook_service.process_event(
                payload
            )
        )

    st.session_state[
        "webhook_demo_result"
    ] = {
        "invalid_signature_accepted":
            invalid_signature_result,
        "valid_signature_accepted":
            valid_signature_result,
        "valid_processing":
            valid_processing_result,
        "duplicate_processing":
            duplicate_processing_result,
    }


if "webhook_demo_result" in st.session_state:
    result = st.session_state[
        "webhook_demo_result"
    ]

    invalid_blocked = not result[
        "invalid_signature_accepted"
    ]

    valid_accepted = result[
        "valid_signature_accepted"
    ]

    duplicate_status = (
        result["duplicate_processing"].get(
            "status"
        )
        if result["duplicate_processing"]
        else "NOT_RUN"
    )

    result_column_1, result_column_2, result_column_3 = (
        st.columns(3)
    )

    with result_column_1:
        render_html(
            f"""
            <div class="security-card blocked-card">
                <div class="eyebrow">
                    Forged request
                </div>

                <h3>
                    {
                        "BLOCKED"
                        if invalid_blocked
                        else "FAILED"
                    }
                </h3>

                <p class="muted">
                    Invalid HMAC signature was rejected
                    before the payload could be processed.
                </p>
            </div>
            """
        )

    with result_column_2:
        render_html(
            f"""
            <div class="security-card success-card">
                <div class="eyebrow">
                    Valid payment event
                </div>

                <h3>
                    {
                        "ACCEPTED"
                        if valid_accepted
                        else "FAILED"
                    }
                </h3>

                <p class="muted">
                    Signature matched and the payment
                    recovery event was recorded.
                </p>
            </div>
            """
        )

    with result_column_3:
        render_html(
            f"""
            <div class="security-card duplicate-card">
                <div class="eyebrow">
                    Repeated event
                </div>

                <h3>
                    {duplicate_status}
                </h3>

                <p class="muted">
                    Idempotency prevented the same event
                    from triggering a second action.
                </p>
            </div>
            """
        )

    all_tests_passed = (
        invalid_blocked
        and valid_accepted
        and duplicate_status
        == "DUPLICATE_IGNORED"
    )

    if all_tests_passed:
        st.success(
            "All webhook security checks passed."
        )

    else:
        st.error(
            "One or more webhook security checks failed."
        )

    st.markdown("### Processing details")

    st.json(
        {
            "valid_event":
                result["valid_processing"],
            "duplicate_event":
                result["duplicate_processing"],
        }
    )


st.markdown("## Recent verified webhook events")

recent_events = webhook_service.list_events()

if recent_events:
    events_dataframe = pd.DataFrame(
        recent_events
    )

    visible_columns = [
        "event_id",
        "event_type",
        "payment_id",
        "payment_link_id",
        "amount",
        "status",
        "received_at",
    ]

    st.dataframe(
        events_dataframe[visible_columns],
        use_container_width=True,
        hide_index=True,
    )

else:
    st.info(
        "Run the security demonstration to create "
        "the first verified webhook event."
    )

st.markdown("## Production safeguards")

st.write(
    {
        "signature_verification":
            "HMAC-SHA256",
        "invalid_request_response":
            "HTTP 401",
        "idempotency_key":
            "Razorpay event ID",
        "duplicate_behaviour":
            "Record once; ignore repeated event",
        "successful_payment_behaviour":
            "Mark case recovered and stop communication",
        "payload_storage":
            "Local audit database for demonstration",
    }
)