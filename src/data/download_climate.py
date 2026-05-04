"""
Climate data access notes and deferred NGFS integration.

Climate-risk analysis is relevant to the final project, but it should not
enter the first production pipeline until the bank-level linkage is defined
carefully. NGFS scenarios are public and useful, but translating them into
bank-level capital or asset-quality impacts requires additional assumptions.

This module therefore documents approved climate sources and intentionally
does not perform automatic downloads yet.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ClimateSourceNote:
    """
    Description of an optional climate-risk data source.
    """

    source_name: str
    institution: str
    access_note: str
    recommended_status: str
    reason: str


def get_climate_source_notes() -> tuple[ClimateSourceNote, ...]:
    """
    Return optional climate data sources for later project phases.
    """
    return (
        ClimateSourceNote(
            source_name="NGFS Climate Scenarios",
            institution="Network for Greening the Financial System",
            access_note=(
                "Public scenario data are available through NGFS/IIASA tools, "
                "CSV/XLSX downloads, API access, and related documentation."
            ),
            recommended_status="defer_to_extension",
            reason=(
                "Useful for transition and physical-risk scenario design, but "
                "bank-level mapping requires sectoral/geographical exposure "
                "assumptions that should be documented before implementation."
            ),
        ),
        ClimateSourceNote(
            source_name="Eurostat climate and environmental statistics",
            institution="European Commission / Eurostat",
            access_note=(
                "Accessible through Eurostat APIs, similar to macroeconomic "
                "datasets."
            ),
            recommended_status="optional_extension",
            reason=(
                "Can support country-level climate vulnerability indicators, "
                "but not sufficient alone for bank-level climate stress testing."
            ),
        ),
        ClimateSourceNote(
            source_name="World Bank Climate Data",
            institution="World Bank",
            access_note="Public API and bulk downloads are available.",
            recommended_status="optional_extension",
            reason=(
                "Useful for country-level indicators; less directly aligned "
                "with EU supervisory bank templates."
            ),
        ),
    )


def climate_download_is_deferred() -> bool:
    """
    Return True because climate ingestion is intentionally deferred.
    """
    return True


if __name__ == "__main__":
    for note in get_climate_source_notes():
        print(f"{note.source_name}: {note.recommended_status}")
