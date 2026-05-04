"""
Network metrics for systemic-risk and common-exposure analysis.

The project builds two network types:

1. bank-sovereign network:
   bank nodes connected to sovereign exposure nodes;

2. common-exposure network:
   bank-to-bank links based on similarity of sovereign exposure profiles.

These networks describe common exposures and concentration channels. They do
not represent direct interbank lending or direct contagion.
"""

from __future__ import annotations

import networkx as nx
import pandas as pd


def build_graph_from_edges(
    edges: pd.DataFrame,
    *,
    source_column: str = "source_node_id",
    target_column: str = "target_node_id",
    weight_column: str = "weight",
) -> nx.Graph:
    """
    Build an undirected weighted graph from an edge table.
    """
    graph = nx.Graph()

    for row in edges.itertuples(index=False):
        source = getattr(row, source_column)
        target = getattr(row, target_column)
        weight = getattr(row, weight_column)

        if pd.isna(source) or pd.isna(target) or pd.isna(weight):
            continue

        if float(weight) <= 0:
            continue

        graph.add_edge(str(source), str(target), weight=float(weight))

    return graph


def calculate_network_metrics(
    graph: nx.Graph,
    *,
    network_type: str,
) -> pd.DataFrame:
    """
    Calculate node-level network metrics.

    Metrics include:

    - degree;
    - weighted degree;
    - degree centrality;
    - eigenvector centrality where feasible;
    - PageRank;
    - betweenness centrality.
    """
    if graph.number_of_nodes() == 0:
        return pd.DataFrame(
            columns=[
                "network_type",
                "node_id",
                "degree",
                "weighted_degree",
                "degree_centrality",
                "eigenvector_centrality",
                "pagerank",
                "betweenness_centrality",
            ]
        )

    degree = dict(graph.degree())
    weighted_degree = dict(graph.degree(weight="weight"))
    degree_centrality = nx.degree_centrality(graph)
    pagerank = nx.pagerank(graph, weight="weight")
    betweenness = nx.betweenness_centrality(graph, weight="weight", normalized=True)

    try:
        eigenvector = nx.eigenvector_centrality(
            graph,
            weight="weight",
            max_iter=1_000,
        )
    except nx.NetworkXException:
        eigenvector = {node: pd.NA for node in graph.nodes}

    rows = []

    for node in graph.nodes:
        rows.append(
            {
                "network_type": network_type,
                "node_id": node,
                "degree": degree.get(node, 0),
                "weighted_degree": weighted_degree.get(node, 0.0),
                "degree_centrality": degree_centrality.get(node, 0.0),
                "eigenvector_centrality": eigenvector.get(node, pd.NA),
                "pagerank": pagerank.get(node, 0.0),
                "betweenness_centrality": betweenness.get(node, 0.0),
            }
        )

    return pd.DataFrame(rows)


def calculate_network_summary(
    graph: nx.Graph,
    *,
    network_type: str,
) -> pd.DataFrame:
    """
    Calculate graph-level network summary statistics.
    """
    number_of_nodes = graph.number_of_nodes()
    number_of_edges = graph.number_of_edges()

    if number_of_nodes == 0:
        density = 0.0
        components = 0
    else:
        density = nx.density(graph)
        components = nx.number_connected_components(graph)

    return pd.DataFrame(
        [
            {
                "network_type": network_type,
                "number_of_nodes": number_of_nodes,
                "number_of_edges": number_of_edges,
                "density": density,
                "connected_components": components,
            }
        ]
    )
