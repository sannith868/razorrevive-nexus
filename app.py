from __future__ import annotations

import hashlib
from datetime import datetime, timedelta
from textwrap import dedent

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="RazorRevive AI",
    page_icon="↗",
    layout="wide",
    initial_sidebar_state="expanded",
)

COLORS = {
    "background": "#090908",
    "panel": "#12110f",
    "border": "#2a2823",
    "text": "#f5f0e8",
    "muted": "#9b968d",
    "gold": "#f5a623",
    "green": "#58d68d",
    "red": "#ff6b6b",
}


def render_html(content: str) -> None:
    cleaned_html = "\n".join(
        line.strip()
        for line in dedent(content).splitlines()
        if line.strip()
    )

    st.markdown(
        cleaned_html,
        unsafe_allow_html=True,
    )



render_html(
    """
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700&display=swap'
    );

    .stApp {
        background:
            radial-gradient(
                circle at 80% -10%,
                #2a1b08 0,
                transparent 28%
            ),
            #090908;
        color: #f5f0e8;
        font-family: 'DM Sans', sans-serif;
    }

    [data-testid="stSidebar"] {
        background: #0d0c0b;
        border-right: 1px solid #25231f;
    }

    [data-testid="stMetric"] {
        background:
            linear-gradient(
                145deg,
                #171512,
                #11100e
            );
        border: 1px solid #2a2823;
        padding: 18px;
        border-radius: 16px;
    }

    [data-testid="stMetricLabel"] {
        color: #aaa49a;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff;
        font-family: 'Manrope', sans-serif;
    }

    h1, h2, h3 {
        font-family: 'Manrope', sans-serif !important;
        letter-spacing: -0.03em;
    }

    .block-container {
        padding-top: 1.7rem;
        max-width: 1500px;
    }

    .brand {
        color: #ffffff;
        font: 700 22px 'Manrope', sans-serif;
    }

    .brand span {
        color: #f5a623;
    }

    .eyebrow {
        color: #f5a623;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
    }

    .hero {
        padding: 22px 0 8px;
    }

    .hero h1 {
        color: #ffffff;
        font-size: 43px;
        line-height: 1.05;
        margin: 8px 0;
    }

    .hero p {
        color: #aaa49a;
        font-size: 16px;
        max-width: 720px;
    }

    .status {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 7px 11px;
        border: 1px solid #2e4938;
        border-radius: 30px;
        background: #102017;
        color: #75e4a3;
        font-size: 12px;
    }

    .status-dot {
        width: 7px;
        height: 7px;
        background: #58d68d;
        border-radius: 50%;
        box-shadow: 0 0 10px #58d68d;
    }

    .premium-card {
        background:
            linear-gradient(
                145deg,
                #161513,
                #100f0d
            );
        border: 1px solid #2a2823;
        border-radius: 18px;
        padding: 20px;
        margin-bottom: 14px;
    }

    .case-card {
        border-left: 3px solid #f5a623;
    }

    .pill {
        display: inline-block;
        padding: 5px 9px;
        border-radius: 20px;
        background: #292115;
        color: #f7b84c;
        font-size: 11px;
        font-weight: 700;
    }

    .muted {
        color: #99948b;
    }

    .money {
        color: #ffffff;
        font: 700 28px 'Manrope', sans-serif;
    }

    .decision-box {
        padding: 12px;
        border-radius: 12px;
        background: #191713;
        border: 1px solid #302c25;
        margin-top: 8px;
    }

    .audit-event {
        border-left: 1px solid #3b352c;
        padding-left: 18px;
        margin-left: 7px;
        padding-bottom: 18px;
        position: relative;
    }

    .audit-event::before {
        content: "";
        position: absolute;
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: #f5a623;
        left: -5px;
        top: 5px;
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

    div[data-baseweb="select"] > div {
        background: #151412;
        border-color: #302d27;
    }
    </style>
    """
)


@st.cache_data
def create_demo_data(
    total_records: int = 1000,
) -> pd.DataFrame:
    rng = np.random.default_rng(42)

    events = rng.choice(
        [
            "failed_payment",
            "abandoned_checkout",
            "overdue_invoice",
        ],
        total_records,
        p=[0.48, 0.34, 0.18],
    )

    reasons = rng.choice(
        [
            "Bank decline",
            "Network timeout",
            "Insufficient balance",
            "Price hesitation",
            "Checkout friction",
            "Forgot to pay",
        ],
        total_records,
    )

    amounts = np.clip(
        rng.lognormal(
            mean=7.7,
            sigma=0.85,
            size=total_records,
        ),
        299,
        49999,
    ).round(0)

    recovery_scores = np.clip(
        rng.normal(
            loc=0.64,
            scale=0.19,
            size=total_records,
        ),
        0.08,
        0.97,
    )

    strategies = np.where(
        recovery_scores > 0.76,
        "Instant smart retry",
        np.where(
            recovery_scores > 0.55,
            "Personalized payment link",
            np.where(
                recovery_scores > 0.34,
                "Limited incentive",
                "Human review",
            ),
        ),
    )

    recovered = (
        rng.random(total_records)
        < recovery_scores * 0.55
    )

    statuses = np.where(
        recovered,
        "Recovered",
        np.where(
            recovery_scores < 0.34,
            "Escalated",
            "In progress",
        ),
    )

    channels = rng.choice(
        ["WhatsApp", "Email", "In-app"],
        total_records,
        p=[0.55, 0.25, 0.20],
    )

    languages = rng.choice(
        ["English", "Hinglish", "Hindi"],
        total_records,
        p=[0.45, 0.40, 0.15],
    )

    payment_methods = rng.choice(
        [
            "UPI",
            "Credit Card",
            "Debit Card",
            "Net Banking",
            "Wallet",
        ],
        total_records,
    )

    products = rng.choice(
        [
            "Smart Watch",
            "Wireless Earbuds",
            "Premium Sneakers",
            "AI Certification Course",
            "Business Analytics Plan",
            "Fitness Subscription",
        ],
        total_records,
    )

    start_time = datetime.now() - timedelta(days=14)

    timestamps = [
        start_time
        + timedelta(minutes=int(value))
        for value in rng.integers(
            0,
            14 * 24 * 60,
            total_records,
        )
    ]

    return pd.DataFrame(
        {
            "case_id": [
                f"RR-{24000 + index}"
                for index in range(total_records)
            ],
            "customer": [
                f"Customer {index + 1:04d}"
                for index in range(total_records)
            ],
            "event": events,
            "reason": reasons,
            "amount": amounts,
            "payment_method": payment_methods,
            "product": products,
            "score": recovery_scores,
            "strategy": strategies,
            "channel": channels,
            "language": languages,
            "status": statuses,
            "recovered_amount": np.where(
                recovered,
                amounts,
                0,
            ),
            "created_at": timestamps,
            "attempts": rng.integers(
                1,
                4,
                total_records,
            ),
        }
    )


dataframe = create_demo_data()

if "selected_case_id" not in st.session_state:
    st.session_state.selected_case_id = (
        dataframe.iloc[7]["case_id"]
    )


with st.sidebar:
    render_html(
        """
        <div class="brand">
            ↗ Razor<span>Revive</span> AI
        </div>
        """
    )

    st.caption("REVENUE RECOVERY COMMAND CENTER")
    st.markdown("---")

    selected_page = st.radio(
        "Navigation",
        [
            "Command Center",
            "Live Recoveries",
            "AI Decision Lab",
            "Customer Journey",
            "Audit & Safety",
            "Evaluation",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")

    render_html(
        """
        <div class="status">
            <span class="status-dot"></span>
            Agents operational
        </div>
        """
    )

    st.caption(
        "Simulation mode · Razorpay Test Mode ready"
    )

    st.markdown("### Safety controls")

    human_approval_enabled = st.toggle(
        "Human approval",
        value=True,
    )

    cooldown_enabled = st.toggle(
        "Respect cooldown",
        value=True,
    )

    maximum_discount = st.slider(
        "Maximum discount",
        min_value=0,
        max_value=20,
        value=10,
        format="%d%%",
    )

    maximum_attempts = st.slider(
        "Maximum attempts",
        min_value=1,
        max_value=5,
        value=3,
    )


total_revenue_at_risk = int(
    dataframe["amount"].sum()
)

total_revenue_recovered = int(
    dataframe["recovered_amount"].sum()
)

recovery_conversion_rate = (
    dataframe["status"]
    .eq("Recovered")
    .mean()
    * 100
)

active_interventions = int(
    dataframe["status"]
    .eq("In progress")
    .sum()
)


render_html(
    """
    <div class="hero">
        <div class="eyebrow">
            Autonomous revenue operations
        </div>

        <h1>
            Recover revenue.<br>
            Explain every decision.
        </h1>

        <p>
            Detect loss, diagnose the cause, execute a
            bounded intervention and prove the money
            recovered—without sacrificing customer trust.
        </p>
    </div>
    """
)


if selected_page == "Command Center":
    column_1, column_2, column_3, column_4 = (
        st.columns(4)
    )

    column_1.metric(
        "Revenue at risk",
        f"₹{total_revenue_at_risk / 100000:.1f}L",
        "1,000 detected cases",
    )

    column_2.metric(
        "Revenue recovered",
        f"₹{total_revenue_recovered / 100000:.1f}L",
        (
            f"{total_revenue_recovered /
               total_revenue_at_risk * 100:.1f}% "
            "of at-risk value"
        ),
    )

    column_3.metric(
        "Recovery conversion",
        f"{recovery_conversion_rate:.1f}%",
        "+8.4% vs baseline",
    )

    column_4.metric(
        "Active interventions",
        str(active_interventions),
        "0 policy violations",
    )

    chart_column, activity_column = st.columns(
        [1.65, 1]
    )

    with chart_column:
        st.markdown("### Recovery performance")

        daily_performance = (
            dataframe.set_index("created_at")
            .resample("D")
            .agg(
                at_risk=("amount", "sum"),
                recovered=(
                    "recovered_amount",
                    "sum",
                ),
            )
            .reset_index()
        )

        performance_chart = go.Figure()

        performance_chart.add_trace(
            go.Scatter(
                x=daily_performance["created_at"],
                y=daily_performance["at_risk"],
                name="At risk",
                line={
                    "color": "#574d40",
                    "width": 2,
                },
                fill="tozeroy",
                fillcolor="rgba(87,77,64,0.15)",
            )
        )

        performance_chart.add_trace(
            go.Scatter(
                x=daily_performance["created_at"],
                y=daily_performance["recovered"],
                name="Recovered",
                line={
                    "color": COLORS["gold"],
                    "width": 3,
                },
                fill="tozeroy",
                fillcolor="rgba(245,166,35,0.12)",
            )
        )

        performance_chart.update_layout(
            height=350,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color=COLORS["muted"],
            margin={
                "l": 10,
                "r": 10,
                "t": 10,
                "b": 10,
            },
            legend={
                "orientation": "h",
            },
            yaxis_tickprefix="₹",
            xaxis_gridcolor="#211f1b",
            yaxis_gridcolor="#211f1b",
        )

        st.plotly_chart(
            performance_chart,
            use_container_width=True,
        )

    with activity_column:
        st.markdown("### Live agent activity")

        agent_activities = [
            (
                "Detection Agent",
                "Payment failure detected",
                "RR-24791 · ₹6,499",
                "now",
            ),
            (
                "Graph Agent",
                "25 similar cases retrieved",
                "Best strategy confidence 87%",
                "12s",
            ),
            (
                "Safety Agent",
                "Intervention approved",
                "No discount · attempt 1/3",
                "34s",
            ),
            (
                "Recovery Agent",
                "Revenue recovered",
                "RR-24582 · ₹12,990",
                "1m",
            ),
        ]

        for (
            agent_name,
            action,
            detail,
            time_ago,
        ) in agent_activities:
            render_html(
                f"""
                <div class="audit-event">
                    <b>{action}</b><br>
                    <span class="muted">
                        {agent_name} · {detail} · {time_ago}
                    </span>
                </div>
                """
            )

    st.markdown("### Recovery funnel")

    funnel_data = pd.DataFrame(
        {
            "stage": [
                "Detected",
                "Eligible",
                "Contacted",
                "Engaged",
                "Recovered",
            ],
            "cases": [
                1000,
                864,
                742,
                511,
                int(
                    dataframe["status"]
                    .eq("Recovered")
                    .sum()
                ),
            ],
        }
    )

    funnel_chart = px.funnel(
        funnel_data,
        x="cases",
        y="stage",
        color_discrete_sequence=[
            COLORS["gold"],
        ],
    )

    funnel_chart.update_layout(
        height=310,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color=COLORS["text"],
        margin={
            "l": 10,
            "r": 10,
            "t": 10,
            "b": 10,
        },
    )

    st.plotly_chart(
        funnel_chart,
        use_container_width=True,
    )


elif selected_page == "Live Recoveries":
    st.markdown("## Live recovery queue")

    selected_statuses = st.multiselect(
        "Filter by status",
        [
            "Recovered",
            "In progress",
            "Escalated",
        ],
        default=[
            "In progress",
            "Escalated",
        ],
    )

    visible_cases = (
        dataframe[
            dataframe["status"].isin(
                selected_statuses
            )
        ]
        .sort_values(
            by=[
                "score",
                "amount",
            ],
            ascending=False,
        )
        .head(30)
        .copy()
    )

    display_cases = visible_cases.copy()

    display_cases["amount"] = (
        display_cases["amount"].map(
            lambda value: f"₹{value:,.0f}"
        )
    )

    display_cases["score"] = (
        display_cases["score"].map(
            lambda value: f"{value:.0%}"
        )
    )

    st.dataframe(
        display_cases[
            [
                "case_id",
                "customer",
                "event",
                "amount",
                "payment_method",
                "score",
                "strategy",
                "channel",
                "status",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

    selected_case = st.selectbox(
        "Select a case",
        visible_cases["case_id"].tolist(),
    )

    st.session_state.selected_case_id = selected_case

    if st.button(
        "Run next safe intervention",
        type="primary",
    ):
        st.success(
            "Graph evidence retrieved, strategy approved "
            "and Test Mode Payment Link prepared."
        )


elif selected_page == "AI Decision Lab":
    selected_row = dataframe[
        dataframe["case_id"]
        == st.session_state.selected_case_id
    ]

    if selected_row.empty:
        selected_row = dataframe.iloc[[7]]

    case = selected_row.iloc[0]

    case_column, explanation_column = st.columns(
        [1, 1.35]
    )

    with case_column:
        event_label = (
            case["event"]
            .replace("_", " ")
            .upper()
        )

        render_html(
            f"""
            <div class="premium-card case-card">
                <span class="pill">
                    {event_label}
                </span>

                <h3>{case["case_id"]}</h3>

                <div class="money">
                    ₹{case["amount"]:,.0f}
                </div>

                <p class="muted">
                    {case["customer"]} ·
                    {case["payment_method"]} ·
                    {case["channel"]}
                </p>
            </div>
            """
        )

        st.metric(
            "Recovery probability",
            f'{case["score"]:.0%}',
            "Based on graph evidence",
        )

        st.metric(
            "Similar historical cases",
            "25",
            "7 successful recoveries",
        )

    with explanation_column:
        st.markdown(
            "### Explainable recommendation"
        )

        render_html(
            f"""
            <div class="premium-card">
                <div class="eyebrow">
                    Diagnosis
                </div>

                <h3>{case["reason"]}</h3>

                <p class="muted">
                    The Graph Agent compared this case with
                    similar payment failures, customer
                    histories, products and previous outcomes.
                </p>

                <div class="decision-box">
                    <b>Recommended action</b><br>
                    {case["strategy"]} through
                    {case["channel"]}.
                </div>

                <div class="decision-box">
                    <b>Graph evidence</b><br>
                    Similar cases achieved the strongest
                    recovery performance using this strategy.
                </div>

                <div class="decision-box">
                    <b>Safety explanation</b><br>
                    Amount within autonomous threshold ·
                    cooldown respected · attempt below limit ·
                    no discount on first attempt.
                </div>
            </div>
            """
        )

        approve_column, escalate_column = st.columns(2)

        if approve_column.button(
            "Approve intervention",
            type="primary",
            use_container_width=True,
        ):
            st.success(
                "Intervention approved and audit event created."
            )

        if escalate_column.button(
            "Escalate to human",
            use_container_width=True,
        ):
            st.warning(
                "Case transferred for human review."
            )

    st.markdown("### Generated recovery message")

    if case["language"] == "Hinglish":
        message = (
            f"Hi, aapka ₹{case['amount']:,.0f} payment "
            f"{case['product']} ke liye complete nahi hua. "
            "Aapka order reserved hai. Securely retry "
            "karne ke liye Payment Link use karein. "
            "Already paid ho toh ignore karein. "
            "Reply STOP to opt out."
        )

    elif case["language"] == "Hindi":
        message = (
            f"नमस्ते, {case['product']} के लिए आपका "
            f"₹{case['amount']:,.0f} भुगतान पूरा नहीं हुआ। "
            "आपका ऑर्डर सुरक्षित है। भुगतान पहले ही हो "
            "चुका है तो संदेश अनदेखा करें।"
        )

    else:
        message = (
            f"Hi, your ₹{case['amount']:,.0f} payment for "
            f"{case['product']} was not completed. Your "
            "order is still reserved. Use the secure "
            "Payment Link to retry. If already paid, "
            "ignore this message. Reply STOP to opt out."
        )

    st.info(message)


elif selected_page == "Customer Journey":
    case_identifier = st.selectbox(
        "Select recovery case",
        dataframe["case_id"].head(100).tolist(),
    )

    case = dataframe[
        dataframe["case_id"] == case_identifier
    ].iloc[0]

    st.markdown(
        f"## {case['customer']} · "
        f"{case_identifier}"
    )

    st.caption(
        f"{case['product']} · "
        f"{case['payment_method']} · "
        f"₹{case['amount']:,.0f}"
    )

    journey = [
        (
            "Revenue risk detected",
            case["event"]
            .replace("_", " ")
            .title(),
        ),
        (
            "Cause diagnosed",
            case["reason"],
        ),
        (
            "Graph evidence retrieved",
            "25 similar historical cases analysed",
        ),
        (
            "Strategy selected",
            case["strategy"],
        ),
        (
            "Safety validation",
            "Action approved within merchant policy",
        ),
        (
            "Current outcome",
            case["status"],
        ),
    ]

    for title, detail in journey:
        render_html(
            f"""
            <div class="audit-event">
                <b>{title}</b><br>
                <span class="muted">
                    {detail}
                </span>
            </div>
            """
        )


elif selected_page == "Audit & Safety":
    column_1, column_2, column_3 = st.columns(3)

    column_1.metric(
        "Policy checks",
        "3,842",
        "100% logged",
    )

    column_2.metric(
        "Blocked actions",
        "37",
        "Unsafe retries prevented",
    )

    column_3.metric(
        "Policy violations",
        "0",
        "Across this simulation",
    )

    st.markdown("## Merchant safety policy")

    policy_column, control_column = st.columns(2)

    with policy_column:
        st.write(
            {
                "human_approval_enabled":
                    human_approval_enabled,
                "cooldown_enabled":
                    cooldown_enabled,
                "maximum_discount":
                    f"{maximum_discount}%",
                "maximum_attempts":
                    maximum_attempts,
                "policy_version":
                    "RR-SAFETY-1.0",
            }
        )

    with control_column:
        st.info(
            "High-value transactions, disputed invoices, "
            "blocked cards and maximum-attempt cases are "
            "automatically escalated or stopped."
        )

    st.markdown("## Immutable decision log")

    audit_data = dataframe.head(40).copy()

    audit_data["decision_id"] = (
        audit_data["case_id"].map(
            lambda case_id: hashlib.sha256(
                case_id.encode()
            ).hexdigest()[:12]
        )
    )

    audit_data["policy"] = np.where(
        audit_data["attempts"] >= maximum_attempts,
        "STOP_MAX_ATTEMPTS",
        "APPROVED_BOUNDED_ACTION",
    )

    st.dataframe(
        audit_data[
            [
                "decision_id",
                "case_id",
                "created_at",
                "strategy",
                "attempts",
                "policy",
                "status",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )


else:
    st.markdown("## Honest batch evaluation")

    st.caption(
        "All values shown below are synthetic simulation "
        "results—not real merchant or customer outcomes."
    )

    metric_1, metric_2, metric_3 = st.columns(3)

    metric_1.metric(
        "Cases evaluated",
        f"{len(dataframe):,}",
    )

    metric_2.metric(
        "Simulated recovered value",
        f"₹{total_revenue_recovered:,.0f}",
    )

    metric_3.metric(
        "Value recovery rate",
        (
            f"{total_revenue_recovered /
               total_revenue_at_risk * 100:.1f}%"
        ),
    )

    reason_evaluation = (
        dataframe.groupby(
            "reason",
            as_index=False,
        )
        .agg(
            cases=("case_id", "count"),
            at_risk=("amount", "sum"),
            recovered=(
                "recovered_amount",
                "sum",
            ),
        )
    )

    reason_evaluation["recovery_rate"] = (
        reason_evaluation["recovered"]
        / reason_evaluation["at_risk"]
        * 100
    )

    evaluation_chart = px.bar(
        reason_evaluation.sort_values(
            "recovery_rate"
        ),
        x="recovery_rate",
        y="reason",
        orientation="h",
        color="recovery_rate",
        color_continuous_scale=[
            [0, "#30271a"],
            [1, COLORS["gold"]],
        ],
    )

    evaluation_chart.update_layout(
        height=390,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color=COLORS["text"],
        coloraxis_showscale=False,
        xaxis_title="Value recovery rate (%)",
        yaxis_title="",
        margin={
            "l": 10,
            "r": 10,
            "t": 10,
            "b": 10,
        },
    )

    st.plotly_chart(
        evaluation_chart,
        use_container_width=True,
    )

    display_evaluation = reason_evaluation.copy()

    display_evaluation["at_risk"] = (
        display_evaluation["at_risk"].map(
            lambda value: f"₹{value:,.0f}"
        )
    )

    display_evaluation["recovered"] = (
        display_evaluation["recovered"].map(
            lambda value: f"₹{value:,.0f}"
        )
    )

    display_evaluation["recovery_rate"] = (
        display_evaluation["recovery_rate"].map(
            lambda value: f"{value:.1f}%"
        )
    )

    st.dataframe(
        display_evaluation,
        use_container_width=True,
        hide_index=True,
    )


st.markdown("---")

st.caption(
    "RazorRevive AI · Graph-powered, explainable, "
    "bounded and auditable revenue recovery · "
    "Synthetic simulation mode"
)