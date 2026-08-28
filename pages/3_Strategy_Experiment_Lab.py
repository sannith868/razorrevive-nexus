from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from services.graph_service import RecoveryGraphService


st.set_page_config(
    page_title="Strategy Experiment Lab",
    page_icon="🧪",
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

    .insight {
        background: #12110f;
        border: 1px solid #2a2823;
        border-left: 3px solid #f5a623;
        border-radius: 14px;
        padding: 17px;
        margin-bottom: 12px;
    }

    .muted {
        color: #99948b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_data() -> pd.DataFrame:
    graph_service = RecoveryGraphService()
    graph_service.build_graph()
    return graph_service.transactions.copy()


@st.cache_data
def run_experiment(
    dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, dict]:
    experiment_data = dataframe.copy()

    categorical_features = [
        "event_type",
        "failure_reason",
        "payment_method",
        "product_category",
        "preferred_channel",
        "preferred_language",
    ]

    numeric_features = [
        "amount",
        "previous_successful_payments",
        "previous_recovery_attempts",
    ]

    feature_columns = (
        categorical_features
        + numeric_features
    )

    features = experiment_data[
        feature_columns
    ]

    target = (
        experiment_data["recovery_success"]
        .astype(int)
    )

    (
        training_features,
        test_features,
        training_target,
        test_target,
        training_indices,
        test_indices,
    ) = train_test_split(
        features,
        target,
        experiment_data.index,
        test_size=0.25,
        random_state=42,
        stratify=target,
    )

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(
                    handle_unknown="ignore"
                ),
                categorical_features,
            ),
            (
                "numeric",
                "passthrough",
                numeric_features,
            ),
        ]
    )

    model = Pipeline(
        steps=[
            (
                "preprocessor",
                preprocessor,
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    random_state=42,
                ),
            ),
        ]
    )

    model.fit(
        training_features,
        training_target,
    )

    probabilities = model.predict_proba(
        test_features
    )[:, 1]

    test_data = experiment_data.loc[
        test_indices
    ].copy()

    test_data["ml_probability"] = (
        probabilities
    )

    test_data["actual_recovery"] = (
        test_target.values
    )

    test_data["actual_recovered_value"] = (
        np.where(
            test_data["actual_recovery"] == 1,
            test_data["amount"],
            0,
        )
    )

    policies = {
        "Generic reminder": (
            pd.Series(
                True,
                index=test_data.index,
            )
        ),
        "Rule-based targeting": (
            (
                test_data[
                    "previous_recovery_attempts"
                ] < 3
            )
            & (
                test_data["amount"] < 20000
            )
            & (
                ~test_data[
                    "failure_reason"
                ].isin(
                    [
                        "invoice_disputed",
                        "card_blocked",
                    ]
                )
            )
        ),
        "ML probability targeting": (
            test_data["ml_probability"]
            >= 0.50
        ),
        "Graph-safe agent": (
            (
                test_data[
                    "recovery_probability"
                ] >= 0.55
            )
            & (
                test_data["amount"] < 20000
            )
            & (
                test_data[
                    "previous_recovery_attempts"
                ] < 3
            )
            & (
                ~test_data[
                    "failure_reason"
                ].isin(
                    [
                        "invoice_disputed",
                        "card_blocked",
                    ]
                )
            )
        ),
    }

    results = []

    cost_per_contact = {
        "Generic reminder": 8.0,
        "Rule-based targeting": 6.0,
        "ML probability targeting": 5.0,
        "Graph-safe agent": 4.0,
    }

    for policy_name, contact_mask in (
        policies.items()
    ):
        contacted = test_data[
            contact_mask
        ]

        contacts = len(contacted)

        recoveries = int(
            contacted[
                "actual_recovery"
            ].sum()
        )

        recovered_value = float(
            contacted[
                "actual_recovered_value"
            ].sum()
        )

        intervention_cost = (
            contacts
            * cost_per_contact[policy_name]
        )

        contact_conversion = (
            recoveries / contacts * 100
            if contacts
            else 0
        )

        net_recovered_value = (
            recovered_value
            - intervention_cost
        )

        results.append(
            {
                "strategy": policy_name,
                "contacts": contacts,
                "recoveries": recoveries,
                "contact_conversion":
                    contact_conversion,
                "recovered_value":
                    recovered_value,
                "intervention_cost":
                    intervention_cost,
                "net_recovered_value":
                    net_recovered_value,
                "customer_contacts_avoided":
                    len(test_data) - contacts,
            }
        )

    result_dataframe = pd.DataFrame(
        results
    )

    predicted_labels = (
        probabilities >= 0.50
    ).astype(int)

    model_metrics = {
        "test_cases": len(test_data),
        "training_cases":
            len(training_features),
        "ml_precision": precision_score(
            test_target,
            predicted_labels,
            zero_division=0,
        ),
        "positive_test_cases": int(
            test_target.sum()
        ),
    }

    return result_dataframe, model_metrics


dataframe = load_data()

st.caption("RAZORREVIVE NEXUS")

st.title("🧪 Recovery Strategy Experiment Lab")

st.write(
    "Compare generic reminders, business rules, "
    "machine-learning targeting and the bounded "
    "graph-powered recovery policy."
)

st.warning(
    "This experiment uses synthetic data. Results "
    "represent controlled simulation outcomes, not "
    "real Razorpay merchant performance."
)

with st.spinner(
    "Training the recovery model and evaluating "
    "four intervention policies..."
):
    results, model_metrics = run_experiment(
        dataframe
    )

best_strategy_row = results.sort_values(
    "contact_conversion",
    ascending=False,
).iloc[0]

metric_1, metric_2, metric_3, metric_4 = (
    st.columns(4)
)

metric_1.metric(
    "Training cases",
    f"{model_metrics['training_cases']:,}",
)

metric_2.metric(
    "Held-out test cases",
    f"{model_metrics['test_cases']:,}",
)

metric_3.metric(
    "ML precision",
    f"{model_metrics['ml_precision']:.1%}",
)

metric_4.metric(
    "Best contact conversion",
    (
        f"{best_strategy_row[
            'contact_conversion'
        ]:.1f}%"
    ),
    best_strategy_row["strategy"],
)

st.markdown("## Policy comparison")

conversion_chart = px.bar(
    results,
    x="strategy",
    y="contact_conversion",
    color="strategy",
    text=results[
        "contact_conversion"
    ].map(
        lambda value: f"{value:.1f}%"
    ),
    color_discrete_map={
        "Generic reminder": "#5d574e",
        "Rule-based targeting": "#69a7ff",
        "ML probability targeting": "#b084f5",
        "Graph-safe agent": "#f5a623",
    },
)

conversion_chart.update_layout(
    height=420,
    showlegend=False,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#f5f0e8",
    xaxis_title="",
    yaxis_title="Recovery conversion (%)",
    yaxis_gridcolor="#211f1b",
)

st.plotly_chart(
    conversion_chart,
    use_container_width=True,
)

value_chart = px.bar(
    results,
    x="strategy",
    y="net_recovered_value",
    color="strategy",
    text=results[
        "net_recovered_value"
    ].map(
        lambda value: f"₹{value:,.0f}"
    ),
    color_discrete_map={
        "Generic reminder": "#5d574e",
        "Rule-based targeting": "#69a7ff",
        "ML probability targeting": "#b084f5",
        "Graph-safe agent": "#f5a623",
    },
)

value_chart.update_layout(
    height=420,
    showlegend=False,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#f5f0e8",
    xaxis_title="",
    yaxis_title="Net simulated value (₹)",
    yaxis_gridcolor="#211f1b",
)

st.plotly_chart(
    value_chart,
    use_container_width=True,
)

st.markdown("## Detailed results")

display_results = results.copy()

display_results["contact_conversion"] = (
    display_results[
        "contact_conversion"
    ].map(
        lambda value: f"{value:.1f}%"
    )
)

for monetary_column in [
    "recovered_value",
    "intervention_cost",
    "net_recovered_value",
]:
    display_results[monetary_column] = (
        display_results[monetary_column].map(
            lambda value: f"₹{value:,.2f}"
        )
    )

st.dataframe(
    display_results,
    use_container_width=True,
    hide_index=True,
)

generic_row = results[
    results["strategy"]
    == "Generic reminder"
].iloc[0]

graph_row = results[
    results["strategy"]
    == "Graph-safe agent"
].iloc[0]

contacts_reduced = (
    generic_row["contacts"]
    - graph_row["contacts"]
)

st.markdown("## Experiment interpretation")

st.markdown(
    f"""
    <div class="insight">
        <b>Bounded targeting</b><br>
        <span class="muted">
            The Graph-safe Agent avoided
            {int(contacts_reduced)} unnecessary customer
            contacts compared with the generic reminder
            policy while preserving high-intent recovery
            opportunities.
        </span>
    </div>

    <div class="insight">
        <b>Honest evaluation</b><br>
        <span class="muted">
            The model was trained on
            {model_metrics["training_cases"]} records and
            evaluated on an unseen held-out set of
            {model_metrics["test_cases"]} records.
        </span>
    </div>

    <div class="insight">
        <b>Safety is part of performance</b><br>
        <span class="muted">
            High-value, disputed, restricted and
            over-contacted cases are excluded from
            autonomous execution even when their predicted
            recovery probability is high.
        </span>
    </div>
    """,
    unsafe_allow_html=True,
)