"""
Network visualisation utilities.

The functions create interactive HTML network visualisations using Plotly.
They are intended for exploratory analysis and dashboard/report outputs.
"""

from __future__ import annotations

from pathlib import Path

import networkx as nx
import pandas as pd
import plotly.graph_objects as go

from src.config import get_settings
from src.network.metrics import build_graph_from_edges
from src.utils.logging import get_logger

logger = get_logger(__name__)


def _edge_trace(
    graph: nx.Graph,
    positions: dict[str, tuple[float, float]],
) -> go.Scatter:
    """
    Create Plotly edge trace.
    """
    edge_x = []
    edge_y = []

    for source, target in graph.edges():
        x0, y0 = positions[source]
        x1, y1 = positions[target]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    return go.Scatter(
        x=edge_x,
        y=edge_y,
        line={"width": 0.5},
        hoverinfo="none",
        mode="lines",
        name="edges",
    )


def _node_trace(
    graph: nx.Graph,
    positions: dict[str, tuple[float, float]],
    nodes: pd.DataFrame,
) -> go.Scatter:
    """
    Create Plotly node trace.
    """
    node_x = []
    node_y = []
    labels = []
    sizes = []

    node_lookup = nodes.set_index("node_id").to_dict(orient="index")

    weighted_degree = dict(graph.degree(weight="weight"))

    for node in graph.nodes():
        x, y = positions[node]
        node_x.append(x)
        node_y.append(y)

        metadata = node_lookup.get(node, {})
        node_type = metadata.get("node_type", "unknown")
        label = metadata.get("label", node)

        labels.append(f"{label}<br>type: {node_type}<br>node: {node}")
        sizes.append(8 + min(weighted_degree.get(node, 0.0), 50.0))

    return go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers",
        hoverinfo="text",
        text=labels,
        marker={
            "showscale": False,
            "size": sizes,
            "line_width": 1,
        },
        name="nodes",
    )


def create_network_figure(
    edges: pd.DataFrame,
    nodes: pd.DataFrame,
    *,
    title: str,
) -> go.Figure:
    """
    Create a Plotly network figure from edges and nodes.
    """
    graph = build_graph_from_edges(edges)

    if graph.number_of_nodes() == 0:
        return go.Figure()

    positions = nx.spring_layout(graph, seed=42, weight="weight", k=0.5)

    figure = go.Figure(
        data=[
            _edge_trace(graph, positions),
            _node_trace(graph, positions, nodes),
        ]
    )

    figure.update_layout(
        title=title,
        showlegend=False,
        hovermode="closest",
        margin={"b": 20, "l": 5, "r": 5, "t": 40},
        xaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
        yaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
    )

    return figure


def build_network_visualizations(
    *,
    processed_data_dir: Path | None = None,
    figures_dir: Path | None = None,
) -> None:
    """
    Build HTML network visualisations.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir
    output_dir = figures_dir or settings.figures_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    bank_sovereign_edges = pd.read_parquet(
        processed_base / "bank_sovereign_edges.parquet"
    )
    common_exposure_edges = pd.read_parquet(
        processed_base / "common_exposure_edges.parquet"
    )
    nodes = pd.read_parquet(processed_base / "network_nodes.parquet")

    # Keep visualisations readable by plotting only strongest common-exposure edges.
    common_top = common_exposure_edges.sort_values("weight", ascending=False).head(500)

    bank_sovereign_top = bank_sovereign_edges.sort_values(
        "weight",
        ascending=False,
    ).head(800)

    bank_sovereign_fig = create_network_figure(
        bank_sovereign_top,
        nodes,
        title="Bank-Sovereign Exposure Network",
    )

    common_exposure_fig = create_network_figure(
        common_top,
        nodes,
        title="Common Sovereign Exposure Network",
    )

    bank_sovereign_path = output_dir / "bank_sovereign_network.html"
    common_exposure_path = output_dir / "common_exposure_network.html"

    bank_sovereign_fig.write_html(bank_sovereign_path)
    common_exposure_fig.write_html(common_exposure_path)

    logger.info("Wrote %s", bank_sovereign_path)
    logger.info("Wrote %s", common_exposure_path)


if __name__ == "__main__":
    build_network_visualizations()
