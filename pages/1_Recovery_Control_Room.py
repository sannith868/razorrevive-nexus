from __future__ import annotations

import pandas as pd
import streamlit as st

from agents.detection_agent import DetectionAgent
from services.recovery_engine import RecoveryEngine


st.set_page_config(
    page_title="Recovery Control Room",
    page_icon="⚡",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(
                circle at 85% 0%,
                #291b08 0,
                transparent 28%
            ),
            #090908;
        color: #f5f0e8;
    }

    [data-testid="stMetric"] {
        background:
            linear-gradient(
                145deg,
                #171512,
                #11100e
            );
        border: 1px solid #2a2823;
        padding: 17px;
        border-radius: 15px;
    }

    .agent-step {
        background: #12110f;
        border: 1px solid #2a2823;
        border-left: 3px solid #f5a623;
        padding: 14px 16px;
        border-radius: 12px;
        margin-bottom: 10px;
    }

    .completed {
        color: #58d68d;
        font-weight: 700;
    }

    .stopped {
        color: #ff6b6b;
        font-weight: 700;
    }

    .evidence-card {
        background:
            linear-gradient(
                145deg,
                #161513,
                #100f0d
            );
        border: 1px solid #2a2823;
        border-radius: 16px;
        padding: 18px;
        margin-bottom: 12px;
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

    .stButton > button:hover {
        background: #ffbd4a;
        color: #120e08;
        border: 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_detection_agent() -> DetectionAgent:
    return DetectionAgent()


@st.cache_resource
def load_recovery_engine() -> RecoveryEngine:
    return RecoveryEngine()


def safe_html(content: str) -> None:
    cleaned = "\n".join(
        line.strip()
        for line in content.splitlines()
        if line.strip()
    )

    st.markdown(
        cleaned,
        unsafe_allow_html=True,
    )


detection_agent = load_detection_agent()
recovery_engine = load_recovery_engine()

st.caption("RAZORREVIVE NEXUS")

st.title("⚡ Recovery Control Room")

st.write(
    "Run the complete graph-powered recovery pipeline "
    "from detection to a bounded Razorpay intervention."
)

st.warning(
    "All customer and transaction data shown here is "
    "synthetic. Razorpay actions remain in Test Mode."
)

priority_cases = (
    detection_agent.detect_revenue_risk(limit=30)
)

priority_dataframe = pd.DataFrame(priority_cases)

case_options = priority_dataframe[
    "transaction_id"
].tolist()

selected_transaction = st.selectbox(
    "Select a revenue-risk transaction",
    case_options,
)

selected_case = priority_dataframe[
    priority_dataframe["transaction_id"]
    == selected_transaction
].iloc[0]

metric_1, metric_2, metric_3, metric_4 = st.columns(4)

metric_1.metric(
    "Amount at risk",
    f"₹{float(selected_case['amount']):,.2f}",
)

metric_2.metric(
    "Recovery probability",
    (
        f"{float(
            selected_case['recovery_probability']
        ):.0%}"
    ),
)

metric_3.metric(
    "Priority",
    str(selected_case["priority_level"]),
)

metric_4.metric(
    "Payment method",
    selected_case["payment_method"],
)

st.markdown("### Selected event")

event_column, policy_column = st.columns(
    [1.4, 1]
)

with event_column:
    safe_html(
        f"""
        <div class="evidence-card">
            <div class="eyebrow">
                Revenue-risk event
            </div>

            <h3>{selected_case["event_type"]}</h3>

            <p class="muted">
                Failure reason:
                {selected_case["failure_reason"]}
            </p>

            <p class="muted">
                Product:
                {selected_case["product_name"]}
            </p>

            <p class="muted">
                Customer channel:
                {selected_case["preferred_channel"]}
            </p>
        </div>
        """
    )

with policy_column:
    st.markdown("#### Execution controls")

    use_test_mode = st.toggle(
        "Create a real Razorpay Test Mode link",
        value=False,
        help=(
            "Keep this disabled during normal testing. "
            "Enabling it creates a genuine sandbox "
            "Payment Link."
        ),
    )

    confirmation = False

    if use_test_mode:
        confirmation = st.checkbox(
            "I confirm that only rzp_test credentials "
            "are configured."
        )

    st.caption(
        "Simulation mode still runs all agents and "
        "creates a simulated Payment Link."
    )

can_execute = (
    not use_test_mode
    or confirmation
)

run_button = st.button(
    "Run complete recovery pipeline",
    type="primary",
    use_container_width=True,
    disabled=not can_execute,
)

if run_button:
    with st.spinner(
        "Running detection, diagnosis, graph retrieval, "
        "strategy selection and safety validation..."
    ):
        try:
            result = recovery_engine.run_recovery(
                transaction_id=selected_transaction,
                execute_test_payment=use_test_mode,
            )

            st.session_state[
                "latest_recovery_result"
            ] = result

        except Exception as error:
            st.error(
                "The recovery pipeline could not finish."
            )

            st.exception(error)


if "latest_recovery_result" in st.session_state:
    result = st.session_state[
        "latest_recovery_result"
    ]

    st.success(
        f"Pipeline completed for "
        f"{result['case_id']}."
    )

    st.markdown("## Live agent execution")

    for step in result["pipeline_steps"]:
        status_class = (
            "completed"
            if step["status"] == "COMPLETED"
            else "stopped"
        )

        safe_html(
            f"""
            <div class="agent-step">
                <b>{step["agent"]}</b>
                <span class="{status_class}">
                    · {step["status"]}
                </span>

                <br>

                <span class="muted">
                    {step["result"]}
                </span>
            </div>
            """
        )

    decision = result["decision"]
    graph_evidence = decision["graph_evidence"]
    safety = decision["safety_evaluation"]

    st.markdown("## Explainable decision")

    diagnosis_column, graph_column, safety_column = (
        st.columns(3)
    )

    with diagnosis_column:
        safe_html(
            f"""
            <div class="evidence-card">
                <div class="eyebrow">
                    Diagnosis Agent
                </div>

                <h3>
                    {
                        decision["diagnosis"][
                            "diagnosis_category"
                        ]
                    }
                </h3>

                <p class="muted">
                    Confidence:
                    {
                        decision["diagnosis"][
                            "diagnosis_confidence"
                        ]
                        * 100
                    :.0f}%
                </p>

                <p class="muted">
                    Recommended delay:
                    {
                        decision["diagnosis"][
                            "recommended_delay_minutes"
                        ]
                    }
                    minutes
                </p>
            </div>
            """
        )

    with graph_column:
        safe_html(
            f"""
            <div class="evidence-card">
                <div class="eyebrow">
                    Recovery Graph
                </div>

                <h3>
                    {graph_evidence["strategy"]}
                </h3>

                <p class="muted">
                    Evidence:
                    {graph_evidence["evidence_count"]}
                    similar cases
                </p>

                <p class="muted">
                    Confidence:
                    {
                        graph_evidence["confidence"]
                        * 100
                    :.0f}%
                </p>
            </div>
            """
        )

    with safety_column:
        safety_colour = (
            "#58d68d"
            if safety["decision"] == "APPROVED"
            else "#ff6b6b"
        )

        safe_html(
            f"""
            <div class="evidence-card">
                <div class="eyebrow">
                    Safety Agent
                </div>

                <h3 style="color:{safety_colour}">
                    {safety["decision"]}
                </h3>

                <p class="muted">
                    Policy:
                    {safety["policy_version"]}
                </p>

                <p class="muted">
                    Violations:
                    {
                        len(
                            safety["violations"]
                        )
                    }
                </p>
            </div>
            """
        )

    st.info(
        decision["decision_explanation"]
    )

    st.markdown("## Recovery action")

    payment_column, message_column = st.columns(
        [1, 1.4]
    )

    with payment_column:
        payment = result["payment"]

        st.write(
            {
                "execution_mode":
                    result["execution_mode"],
                "payment_status":
                    payment.get("status"),
                "payment_link_id":
                    payment.get("payment_link_id"),
                "reference_id":
                    payment.get("reference_id"),
            }
        )

        payment_url = payment.get("short_url")

        if payment_url:
            st.link_button(
                "Open secure Test Payment Link",
                payment_url,
                use_container_width=True,
            )

    with message_column:
        communication = result[
            "communication"
        ]

        if communication.get(
            "message_generated"
        ):
            st.markdown(
                "#### Customer recovery message"
            )

            st.info(
                communication["message"]
            )

            st.caption(
                f"Channel: "
                f"{communication.get('channel')} · "
                f"Language: "
                f"{communication.get('language')} · "
                f"Scheduled after: "
                f"{communication.get(
                    'scheduled_after_minutes'
                )} minutes"
            )

        else:
            st.warning(
                communication.get(
                    "reason",
                    "Communication was not generated.",
                )
            )

    st.markdown("## Immutable audit trail")

    audit_dataframe = pd.DataFrame(
        result["audit_events"]
    )

    if not audit_dataframe.empty:
        st.dataframe(
            audit_dataframe,
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info(
            "No audit events were recorded."
        )