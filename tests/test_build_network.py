import pandas as pd
from src.network.build_network import (
    build_bank_sovereign_edges,
    build_common_exposure_edges,
)


def test_build_bank_sovereign_edges() -> None:
    exposure_panel = pd.DataFrame(
        {
            "bank_id": ["A", "A", "B"],
            "lei_code": ["A", "A", "B"],
            "bank_country_code": ["IT", "IT", "DE"],
            "sovereign_country_code": ["1", "2", "1"],
            "reference_date": pd.to_datetime(
                ["2024-06-30", "2024-06-30", "2024-06-30"]
            ),
            "amount": [100.0, 50.0, 200.0],
        }
    )

    edges = build_bank_sovereign_edges(exposure_panel)

    assert len(edges) == 3
    assert set(edges["edge_type"]) == {"bank_sovereign_exposure"}
    assert edges["weight"].sum() == 350.0


def test_build_common_exposure_edges() -> None:
    bank_sovereign_edges = pd.DataFrame(
        {
            "bank_id": ["A", "A", "B", "B"],
            "bank_country_code": ["IT", "IT", "DE", "DE"],
            "sovereign_country_code": ["1", "2", "1", "2"],
            "exposure_share": [0.8, 0.2, 0.7, 0.3],
        }
    )

    edges = build_common_exposure_edges(
        bank_sovereign_edges,
        minimum_similarity=0.1,
    )

    assert len(edges) == 1
    assert edges.loc[0, "bank_id_left"] == "A"
    assert edges.loc[0, "bank_id_right"] == "B"
    assert edges.loc[0, "weight"] > 0
