from __future__ import annotations

import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from services.graph_service import RecoveryGraphService


st.set_page_config(
    page_title="Recovery Intelligence Graph",
    page_icon="🕸️",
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

    .result-card {
        background:
            linear-gradient(
                145deg,
                #171512,
                #100f0d
            );
        border: 1px solid #2a2823;
        border-left: 3px solid #f5a623;
        border-radius: 15px;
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
    </style>
    """,
    unsafe_allow_html=True,
)


NODE_COLORS = {
    "customer": "#69a7ff",
    "transaction": "#f5a623",
    "failure": "#ff6b6b",
    "payment_method": "#b084f5",
    "product": "#59d4c7",
    "strategy": "#58d68d",
    "similar_transaction": "#f7c873",
    "outcome": "#ffffff",
}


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
def load_graph_service() -> RecoveryGraphService:
    service = RecoveryGraphService()
    service.build_graph()
    return service


def shorten(value: str, limit: int = 18) -> str:
    value = str(value).replace("_", " ")

    if len(value) <= limit:
        return value

    return value[: limit - 1] + "…"


def build_visual_graph(
    selected_case: dict,
    similar_cases: list[dict],
) -> nx.Graph:
    graph = nx.Graph()

    customer_node = (
        f"Customer:{selected_case['customer_id']}"
    )

    transaction_node = (
        f"Transaction:"
        f"{selected_case['transaction_id']}"
    )

    failure_node = (
        f"Failure:{selected_case['failure_reason']}"
    )

    payment_method_node = (
        f"Method:{selected_case['payment_method']}"
    )

    product_node = (
        f"Product:{selected_case['product_name']}"
    )

    strategy_node = (
        f"Strategy:"
        f"{selected_case['recommended_strategy']}"
    )

    graph.add_node(
        customer_node,
        node_type="customer",
        label=selected_case["customer_id"],
        hover=(
            f"Customer: {selected_case['customer_id']}<br>"
            f"City: {selected_case['city']}<br>"
            f"Language: "
            f"{selected_case['preferred_language']}"
        ),
    )

    graph.add_node(
        transaction_node,
        node_type="transaction",
        label=selected_case["transaction_id"],
        hover=(
            f"Transaction: "
            f"{selected_case['transaction_id']}<br>"
            f"Amount: ₹"
            f"{float(selected_case['amount']):,.2f}<br>"
            f"Event: {selected_case['event_type']}<br>"
            f"Probability: "
            f"{float(
                selected_case[
                    'recovery_probability'
                ]
            ):.0%}"
        ),
    )

    graph.add_node(
        failure_node,
        node_type="failure",
        label=selected_case["failure_reason"],
        hover=(
            f"Failure reason: "
            f"{selected_case['failure_reason']}"
        ),
    )

    graph.add_node(
        payment_method_node,
        node_type="payment_method",
        label=selected_case["payment_method"],
        hover=(
            f"Payment method: "
            f"{selected_case['payment_method']}"
        ),
    )

    graph.add_node(
        product_node,
        node_type="product",
        label=selected_case["product_name"],
        hover=(
            f"Product: {selected_case['product_name']}<br>"
            f"Category: "
            f"{selected_case['product_category']}"
        ),
    )

    graph.add_node(
        strategy_node,
        node_type="strategy",
        label=selected_case[
            "recommended_strategy"
        ],
        hover=(
            f"Recommended strategy: "
            f"{selected_case[
                'recommended_strategy'
            ]}"
        ),
    )

    graph.add_edge(
        customer_node,
        transaction_node,
        relationship="ATTEMPTED",
    )

    graph.add_edge(
        transaction_node,
        failure_node,
        relationship="FAILED_BECAUSE",
    )

    graph.add_edge(
        transaction_node,
        payment_method_node,
        relationship="USED_METHOD",
    )

    graph.add_edge(
        transaction_node,
        product_node,
        relationship="FOR_PRODUCT",
    )

    graph.add_edge(
        transaction_node,
        strategy_node,
        relationship="RECOMMENDED",
    )

    for index, similar_case in enumerate(
        similar_cases[:8]
    ):
        similar_node = (
            f"Similar {index + 1}:"
            f"{similar_case['transaction_id']}"
        )

        recovered = bool(
            similar_case["recovery_success"]
        )

        outcome_text = (
            "Recovered"
            if recovered
            else "Not recovered"
        )

        outcome_node = (
            f"Outcome {index + 1}:{outcome_text}"
        )

        graph.add_node(
            similar_node,
            node_type="similar_transaction",
            label=similar_case["transaction_id"],
            hover=(
                f"Similar transaction: "
                f"{similar_case['transaction_id']}<br>"
                f"Amount: ₹"
                f"{float(similar_case['amount']):,.2f}<br>"
                f"Similarity score: "
                f"{similar_case['similarity_score']}<br>"
                f"Strategy: "
                f"{similar_case[
                    'recommended_strategy'
                ]}"
            ),
        )

        graph.add_node(
            outcome_node,
            node_type="outcome",
            label=outcome_text,
            hover=(
                f"Outcome: {outcome_text}<br>"
                f"Recovered amount: ₹"
                f"{float(
                    similar_case[
                        'recovered_amount'
                    ]
                ):,.2f}"
            ),
        )

        graph.add_edge(
            failure_node,
            similar_node,
            relationship="SIMILAR_FAILURE",
        )

        graph.add_edge(
            similar_node,
            outcome_node,
            relationship="RESULTED_IN",
        )

        if (
            similar_case["recommended_strategy"]
            == selected_case[
                "recommended_strategy"
            ]
        ):
            graph.add_edge(
                similar_node,
                strategy_node,
                relationship="USED_STRATEGY",
            )

    return graph


def create_figure(
    graph: nx.Graph,
) -> go.Figure:
    positions = nx.spring_layout(
        graph,
        seed=42,
        k=1.2,
        iterations=100,
    )

    edge_x = []
    edge_y = []

    for source, target in graph.edges():
        source_x, source_y = positions[source]
        target_x, target_y = positions[target]

        edge_x.extend(
            [
                source_x,
                target_x,
                None,
            ]
        )

        edge_y.extend(
            [
                source_y,
                target_y,
                None,
            ]
        )

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        hoverinfo="none",
        line={
            "width": 1.2,
            "color": "#514a40",
        },
    )

    traces = [edge_trace]

    available_node_types = sorted(
        {
            attributes["node_type"]
            for _, attributes
            in graph.nodes(data=True)
        }
    )

    for node_type in available_node_types:
        node_x = []
        node_y = []
        node_labels = []
        node_hover = []

        for node, attributes in graph.nodes(
            data=True
        ):
            if (
                attributes["node_type"]
                != node_type
            ):
                continue

            x_position, y_position = (
                positions[node]
            )

            node_x.append(x_position)
            node_y.append(y_position)

            node_labels.append(
                shorten(attributes["label"])
            )

            node_hover.append(
                attributes["hover"]
            )

        marker_size = 32

        if node_type == "transaction":
            marker_size = 50

        elif node_type in {
            "customer",
            "strategy",
        }:
            marker_size = 42

        traces.append(
            go.Scatter(
                x=node_x,
                y=node_y,
                mode="markers+text",
                name=(
                    node_type
                    .replace("_", " ")
                    .title()
                ),
                text=node_labels,
                textposition="bottom center",
                textfont={
                    "size": 10,
                    "color": "#ded8cf",
                },
                hovertext=node_hover,
                hoverinfo="text",
                marker={
                    "size": marker_size,
                    "color": NODE_COLORS.get(
                        node_type,
                        "#ffffff",
                    ),
                    "line": {
                        "width": 2,
                        "color": "#090908",
                    },
                },
            )
        )

    figure = go.Figure(data=traces)

    figure.update_layout(
        height=650,
        showlegend=True,
        hovermode="closest",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={
            "color": "#f5f0e8",
        },
        margin={
            "l": 10,
            "r": 10,
            "t": 20,
            "b": 10,
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "center",
            "x": 0.5,
        },
        xaxis={
            "showgrid": False,
            "zeroline": False,
            "showticklabels": False,
        },
        yaxis={
            "showgrid": False,
            "zeroline": False,
            "showticklabels": False,
        },
    )

    return figure


graph_service = load_graph_service()
transactions = graph_service.transactions.copy()
summary = graph_service.get_summary()

st.caption("RAZORREVIVE NEXUS")

st.title("🕸️ Recovery Intelligence Graph")

st.write(
    "Explore how customers, transactions, payment "
    "failures, strategies and outcomes are connected."
)

metric_1, metric_2, metric_3, metric_4 = (
    st.columns(4)
)

metric_1.metric(
    "Graph nodes",
    f"{summary['total_nodes']:,}",
)

metric_2.metric(
    "Relationships",
    f"{summary['total_relationships']:,}",
)

metric_3.metric(
    "Customers",
    f"{summary['customers']:,}",
)

metric_4.metric(
    "Transactions",
    f"{summary['transactions']:,}",
)

transaction_ids = (
    transactions["transaction_id"].tolist()
)

default_index = min(
    755,
    len(transaction_ids) - 1,
)

selected_transaction_id = st.selectbox(
    "Select a transaction to investigate",
    transaction_ids,
    index=default_index,
)

selected_case = (
    transactions[
        transactions["transaction_id"]
        == selected_transaction_id
    ]
    .iloc[0]
    .to_dict()
)

# The transaction ID is passed positionally because the
# Graph Service method uses the parameter name "tid".
similar_cases = (
    graph_service.find_similar_cases(
        selected_transaction_id,
        limit=25,
    )
)

recommendation = (
    graph_service.recommend_from_graph(
        selected_transaction_id
    )
)

visual_graph = build_visual_graph(
    selected_case=selected_case,
    similar_cases=similar_cases,
)

figure = create_figure(visual_graph)

st.plotly_chart(
    figure,
    use_container_width=True,
)

st.caption(
    "Hover over any node to inspect its details. "
    "The graph shows the selected transaction and "
    "its eight closest historical neighbours."
)

st.markdown("## Graph-generated recommendation")

recommendation_column, evidence_column = (
    st.columns([1.2, 1])
)

with recommendation_column:
    render_html(
        f"""
        <div class="result-card">
            <div class="eyebrow">
                Next best action
            </div>

            <h2>{recommendation["strategy"]}</h2>

            <p class="muted">
                Graph confidence:
                {recommendation["confidence"]:.0%}
            </p>

            <p>
                {recommendation["explanation"]}
            </p>
        </div>
        """
    )

with evidence_column:
    successful_cases = recommendation.get(
        "successful_similar_cases",
        0,
    )

    st.write(
        {
            "selected_transaction":
                selected_transaction_id,
            "failure_reason":
                selected_case["failure_reason"],
            "payment_method":
                selected_case["payment_method"],
            "similar_cases_analysed":
                recommendation["evidence_count"],
            "successful_similar_cases":
                successful_cases,
        }
    )

st.markdown("## Similar historical evidence")

similar_dataframe = pd.DataFrame(
    similar_cases
)

display_columns = [
    "transaction_id",
    "amount",
    "payment_method",
    "failure_reason",
    "recommended_strategy",
    "recovery_success",
    "recovered_amount",
    "similarity_score",
]

available_columns = [
    column
    for column in display_columns
    if column in similar_dataframe.columns
]

st.dataframe(
    similar_dataframe[available_columns],
    use_container_width=True,
    hide_index=True,
)