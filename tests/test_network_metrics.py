import pandas as pd
from src.network.metrics import build_graph_from_edges, calculate_network_metrics


def test_build_graph_from_edges_creates_weighted_graph() -> None:
    edges = pd.DataFrame(
        {
            "source_node_id": ["BANK_A", "BANK_B"],
            "target_node_id": ["SOV_1", "SOV_1"],
            "weight": [10.0, 20.0],
        }
    )

    graph = build_graph_from_edges(edges)

    assert graph.number_of_nodes() == 3
    assert graph.number_of_edges() == 2
    assert graph["BANK_A"]["SOV_1"]["weight"] == 10.0


def test_calculate_network_metrics_returns_node_rows() -> None:
    edges = pd.DataFrame(
        {
            "source_node_id": ["BANK_A", "BANK_B"],
            "target_node_id": ["SOV_1", "SOV_1"],
            "weight": [10.0, 20.0],
        }
    )

    graph = build_graph_from_edges(edges)
    metrics = calculate_network_metrics(graph, network_type="test_network")

    assert len(metrics) == 3
    assert set(metrics["network_type"]) == {"test_network"}
    assert "pagerank" in metrics.columns
