"""
Build systemic-risk network datasets from EBA sovereign exposures.

This module builds:

1. bank-sovereign exposure edges;
2. bank-to-bank common-exposure edges;
3. network nodes;
4. network metrics.

The network analysis is based on common exposures. It does not represent direct
interbank exposures or direct contagion.
"""

from __future__ import annotations

from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import get_settings
from src.data.validation import check_not_empty, validation_results_to_frame
from src.network.metrics import (
    build_graph_from_edges,
    calculate_network_metrics,
    calculate_network_summary,
)
from src.utils.logging import get_logger

logger = get_logger(__name__)


MIN_COMMON_EXPOSURE_SIMILARITY = 0.75


def _latest_reference_date(dataframe: pd.DataFrame) -> pd.Timestamp:
    """
    Return the latest available reference date.
    """
    dates = pd.to_datetime(dataframe["reference_date"], errors="coerce").dropna()

    if dates.empty:
        msg = "Cannot determine latest reference date from exposure panel."
        raise ValueError(msg)

    return dates.max()


def build_bank_sovereign_edges(
    exposure_panel: pd.DataFrame,
    *,
    reference_date: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """
    Build bank-sovereign exposure edge table.

    Each edge connects a bank to a sovereign exposure bucket.
    """
    working = exposure_panel.copy()
    working["reference_date"] = pd.to_datetime(
        working["reference_date"],
        errors="coerce",
    )

    selected_date = reference_date or _latest_reference_date(working)

    working = working[
        (working["reference_date"] == selected_date)
        & working["amount"].notna()
        & (working["amount"] > 0)
        & working["sovereign_country_code"].notna()
        & (working["sovereign_country_code"].astype(str).str.strip() != "")
    ].copy()

    grouped = (
        working.groupby(
            [
                "bank_id",
                "lei_code",
                "bank_country_code",
                "sovereign_country_code",
                "reference_date",
            ],
            as_index=False,
        )
        .agg(exposure_amount=("amount", "sum"))
        .copy()
    )

    totals = (
        grouped.groupby("bank_id", as_index=False)
        .agg(total_bank_sovereign_exposure=("exposure_amount", "sum"))
        .copy()
    )

    edges = grouped.merge(totals, on="bank_id", how="left")

    edges["source_node_id"] = "BANK_" + edges["bank_id"].astype(str)
    edges["target_node_id"] = "SOV_" + edges["sovereign_country_code"].astype(str)
    edges["source_node_type"] = "bank"
    edges["target_node_type"] = "sovereign"
    edges["edge_type"] = "bank_sovereign_exposure"
    edges["weight"] = edges["exposure_amount"]
    edges["exposure_share"] = edges["exposure_amount"] / edges[
        "total_bank_sovereign_exposure"
    ].replace(0, pd.NA)

    output = edges[
        [
            "source_node_id",
            "target_node_id",
            "source_node_type",
            "target_node_type",
            "edge_type",
            "reference_date",
            "bank_id",
            "lei_code",
            "bank_country_code",
            "sovereign_country_code",
            "exposure_amount",
            "total_bank_sovereign_exposure",
            "exposure_share",
            "weight",
        ]
    ].sort_values(["bank_country_code", "bank_id", "sovereign_country_code"])

    return output.reset_index(drop=True)


def _cosine_similarity(left: np.ndarray, right: np.ndarray) -> float:
    """
    Calculate cosine similarity between two exposure-share vectors.
    """
    denominator = np.linalg.norm(left) * np.linalg.norm(right)

    if denominator == 0:
        return 0.0

    return float(np.dot(left, right) / denominator)


def build_common_exposure_edges(
    bank_sovereign_edges: pd.DataFrame,
    *,
    minimum_similarity: float = MIN_COMMON_EXPOSURE_SIMILARITY,
) -> pd.DataFrame:
    """
    Build bank-to-bank common-exposure edges.

    Two banks are linked when their sovereign exposure-share vectors are
    sufficiently similar.
    """
    pivot = bank_sovereign_edges.pivot_table(
        index="bank_id",
        columns="sovereign_country_code",
        values="exposure_share",
        aggfunc="sum",
        fill_value=0.0,
    )

    bank_country = (
        bank_sovereign_edges[["bank_id", "bank_country_code"]]
        .drop_duplicates()
        .set_index("bank_id")["bank_country_code"]
        .to_dict()
    )

    rows = []

    for left_bank, right_bank in combinations(pivot.index, 2):
        left_vector = pivot.loc[left_bank].to_numpy(dtype=float)
        right_vector = pivot.loc[right_bank].to_numpy(dtype=float)

        similarity = _cosine_similarity(left_vector, right_vector)

        if similarity < minimum_similarity:
            continue

        rows.append(
            {
                "source_node_id": f"BANK_{left_bank}",
                "target_node_id": f"BANK_{right_bank}",
                "source_node_type": "bank",
                "target_node_type": "bank",
                "edge_type": "common_sovereign_exposure_similarity",
                "bank_id_left": left_bank,
                "bank_id_right": right_bank,
                "bank_country_left": bank_country.get(left_bank),
                "bank_country_right": bank_country.get(right_bank),
                "weight": similarity,
                "common_exposure_similarity": similarity,
            }
        )

    return pd.DataFrame(rows)


def build_network_nodes(
    bank_sovereign_edges: pd.DataFrame,
    common_exposure_edges: pd.DataFrame,
) -> pd.DataFrame:
    """
    Build node table for bank and sovereign nodes.
    """
    bank_nodes = bank_sovereign_edges[
        ["source_node_id", "bank_id", "bank_country_code"]
    ].drop_duplicates()

    bank_nodes = bank_nodes.rename(columns={"source_node_id": "node_id"})
    bank_nodes["node_type"] = "bank"
    bank_nodes["country_code"] = bank_nodes["bank_country_code"]
    bank_nodes["label"] = bank_nodes["bank_id"]

    sovereign_nodes = bank_sovereign_edges[
        ["target_node_id", "sovereign_country_code"]
    ].drop_duplicates()

    sovereign_nodes = sovereign_nodes.rename(columns={"target_node_id": "node_id"})
    sovereign_nodes["node_type"] = "sovereign"
    sovereign_nodes["country_code"] = sovereign_nodes["sovereign_country_code"]
    sovereign_nodes["label"] = "Sovereign " + sovereign_nodes[
        "sovereign_country_code"
    ].astype(str)

    sovereign_nodes["bank_id"] = pd.NA
    sovereign_nodes["bank_country_code"] = pd.NA

    nodes = pd.concat(
        [
            bank_nodes[["node_id", "node_type", "label", "bank_id", "country_code"]],
            sovereign_nodes[
                ["node_id", "node_type", "label", "bank_id", "country_code"]
            ],
        ],
        ignore_index=True,
    )

    common_bank_nodes = pd.concat(
        [
            common_exposure_edges[["source_node_id"]].rename(
                columns={"source_node_id": "node_id"}
            ),
            common_exposure_edges[["target_node_id"]].rename(
                columns={"target_node_id": "node_id"}
            ),
        ],
        ignore_index=True,
    ).drop_duplicates()

    if not common_bank_nodes.empty:
        nodes = nodes.merge(
            common_bank_nodes.assign(in_common_exposure_network=True),
            on="node_id",
            how="left",
        )
        nodes["in_common_exposure_network"] = nodes[
            "in_common_exposure_network"
        ].fillna(False)
    else:
        nodes["in_common_exposure_network"] = False

    return nodes.drop_duplicates(subset=["node_id"]).reset_index(drop=True)


def build_network_outputs(
    *,
    processed_data_dir: Path | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Build all network outputs.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir

    exposure_panel = pd.read_parquet(processed_base / "exposure_panel.parquet")

    bank_sovereign_edges = build_bank_sovereign_edges(exposure_panel)
    common_exposure_edges = build_common_exposure_edges(bank_sovereign_edges)
    network_nodes = build_network_nodes(bank_sovereign_edges, common_exposure_edges)

    bank_sovereign_graph = build_graph_from_edges(bank_sovereign_edges)
    common_exposure_graph = build_graph_from_edges(common_exposure_edges)

    metrics = pd.concat(
        [
            calculate_network_metrics(
                bank_sovereign_graph,
                network_type="bank_sovereign",
            ),
            calculate_network_metrics(
                common_exposure_graph,
                network_type="common_exposure",
            ),
        ],
        ignore_index=True,
    )

    summaries = pd.concat(
        [
            calculate_network_summary(
                bank_sovereign_graph,
                network_type="bank_sovereign",
            ),
            calculate_network_summary(
                common_exposure_graph,
                network_type="common_exposure",
            ),
        ],
        ignore_index=True,
    )

    metrics = metrics.merge(
        network_nodes[["node_id", "node_type", "country_code", "label"]],
        on="node_id",
        how="left",
    )

    metrics = metrics.merge(
        summaries[["network_type", "number_of_nodes", "number_of_edges", "density"]],
        on="network_type",
        how="left",
    )

    processed_base.mkdir(parents=True, exist_ok=True)

    bank_sovereign_edges.to_parquet(
        processed_base / "bank_sovereign_edges.parquet",
        index=False,
    )
    common_exposure_edges.to_parquet(
        processed_base / "common_exposure_edges.parquet",
        index=False,
    )
    network_nodes.to_parquet(
        processed_base / "network_nodes.parquet",
        index=False,
    )
    metrics.to_parquet(
        processed_base / "network_metrics.parquet",
        index=False,
    )

    validation = validation_results_to_frame(
        [
            check_not_empty(
                bank_sovereign_edges,
                table_name="bank_sovereign_edges",
            ),
            check_not_empty(
                common_exposure_edges,
                table_name="common_exposure_edges",
            ),
            check_not_empty(network_nodes, table_name="network_nodes"),
            check_not_empty(metrics, table_name="network_metrics"),
        ]
    )
    validation.to_parquet(
        processed_base / "network_metrics_validation.parquet",
        index=False,
    )

    logger.info(
        "Wrote network outputs: %s bank-sovereign edges, %s common-exposure edges.",
        len(bank_sovereign_edges),
        len(common_exposure_edges),
    )

    return bank_sovereign_edges, common_exposure_edges, network_nodes, metrics


if __name__ == "__main__":
    build_network_outputs()
