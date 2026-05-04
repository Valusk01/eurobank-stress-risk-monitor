"""
Registry of approved free public data sources.

This module defines the official public sources approved for the project.
It does not download data. Download logic belongs in the source-specific
downloader modules.

The registry is intentionally explicit: later project phases should not
introduce paid, proprietary, or legally ambiguous datasets without documenting
and approving them first.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class SourceFile:
    """
    Metadata for a downloadable source file or API response.

    Attributes
    ----------
    file_id:
        Stable internal identifier.
    source_name:
        Human-readable source name.
    institution:
        Institution publishing the data.
    url:
        Official public URL or API endpoint.
    relative_dir:
        Directory below data/raw/ where the file should be stored.
    filename:
        Local filename for the raw download.
    expected_format:
        Expected raw format, e.g. csv, xlsx, json, sdmx_csv, tsv.
    mandatory:
        Whether the source belongs to the first production pipeline.
    description:
        Short explanation of why the source is useful.
    """

    file_id: str
    source_name: str
    institution: str
    url: str
    relative_dir: str
    filename: str
    expected_format: str
    mandatory: bool
    description: str


APPROVED_SOURCE_FILES: Final[tuple[SourceFile, ...]] = (
    # ---------------------------------------------------------------------
    # EBA Transparency Exercise 2024
    # ---------------------------------------------------------------------
    SourceFile(
        file_id="eba_te2024_credit_risk",
        source_name="EBA Transparency Exercise 2024",
        institution="European Banking Authority",
        url=(
            "https://www.eba.europa.eu/assets/TE2024/" "Full_database/256109/tr_cre.csv"
        ),
        relative_dir="eba/transparency_2024",
        filename="tr_cre.csv",
        expected_format="csv",
        mandatory=True,
        description=(
            "Bank-level credit risk exposures from the EBA 2024 "
            "Transparency Exercise."
        ),
    ),
    SourceFile(
        file_id="eba_te2024_market_risk",
        source_name="EBA Transparency Exercise 2024",
        institution="European Banking Authority",
        url=(
            "https://www.eba.europa.eu/assets/TE2024/" "Full_database/256109/tr_mrk.csv"
        ),
        relative_dir="eba/transparency_2024",
        filename="tr_mrk.csv",
        expected_format="csv",
        mandatory=False,
        description=(
            "Bank-level market risk information from the EBA 2024 "
            "Transparency Exercise. This is optional for the first modelling "
            "pass, but useful for later financial-risk extensions."
        ),
    ),
    SourceFile(
        file_id="eba_te2024_sovereign_exposures",
        source_name="EBA Transparency Exercise 2024",
        institution="European Banking Authority",
        url=(
            "https://www.eba.europa.eu/assets/TE2024/" "Full_database/256109/tr_sov.csv"
        ),
        relative_dir="eba/transparency_2024",
        filename="tr_sov.csv",
        expected_format="csv",
        mandatory=True,
        description=(
            "Bank-by-bank sovereign exposures by sovereign issuer country. "
            "This is the core source for bank-sovereign and common-exposure "
            "network analysis."
        ),
    ),
    SourceFile(
        file_id="eba_te2024_other_templates",
        source_name="EBA Transparency Exercise 2024",
        institution="European Banking Authority",
        url=(
            "https://www.eba.europa.eu/assets/TE2024/" "Full_database/256109/tr_oth.csv"
        ),
        relative_dir="eba/transparency_2024",
        filename="tr_oth.csv",
        expected_format="csv",
        mandatory=True,
        description=(
            "Other EBA templates including key metrics, capital, leverage, "
            "profit and loss, RWAs, assets and liabilities, and asset quality."
        ),
    ),
    SourceFile(
        file_id="eba_te2024_data_dictionary",
        source_name="EBA Transparency Exercise 2024 Data Dictionary",
        institution="European Banking Authority",
        url=(
            "https://www.eba.europa.eu/assets/TE2024/" "Full_database/256109/SDD.xlsx"
        ),
        relative_dir="eba/transparency_2024",
        filename="SDD.xlsx",
        expected_format="xlsx",
        mandatory=True,
        description=(
            "Official EBA data dictionary for the 2024 Transparency Exercise " "files."
        ),
    ),
    SourceFile(
        file_id="eba_te2024_metadata",
        source_name="EBA Transparency Exercise 2024 Metadata",
        institution="European Banking Authority",
        url=(
            "https://www.eba.europa.eu/assets/TE2024/"
            "Full_database/256109/TR_Metadata.xlsx"
        ),
        relative_dir="eba/transparency_2024",
        filename="TR_Metadata.xlsx",
        expected_format="xlsx",
        mandatory=True,
        description=(
            "Official EBA metadata workbook for the 2024 Transparency Exercise "
            "files."
        ),
    ),
    # ---------------------------------------------------------------------
    # ECB Data Portal: selected financial conditions series
    # ---------------------------------------------------------------------
    SourceFile(
        file_id="ecb_main_refinancing_rate",
        source_name="ECB Data Portal",
        institution="European Central Bank",
        url=(
            "https://data-api.ecb.europa.eu/service/data/FM/"
            "D.U2.EUR.4F.KR.MRR_FR.LEV"
            "?startPeriod=1999-01-01&detail=dataonly"
        ),
        relative_dir="ecb/financial_conditions",
        filename="main_refinancing_rate.csv",
        expected_format="sdmx_csv",
        mandatory=True,
        description=(
            "ECB main refinancing operations fixed-rate tender series. "
            "Used as a monetary-policy-rate proxy in stress scenarios."
        ),
    ),
    SourceFile(
        file_id="ecb_deposit_facility_rate",
        source_name="ECB Data Portal",
        institution="European Central Bank",
        url=(
            "https://data-api.ecb.europa.eu/service/data/FM/"
            "D.U2.EUR.4F.KR.DFR.LEV"
            "?startPeriod=1999-01-01&detail=dataonly"
        ),
        relative_dir="ecb/financial_conditions",
        filename="deposit_facility_rate.csv",
        expected_format="sdmx_csv",
        mandatory=True,
        description=(
            "ECB deposit facility rate. Used as a short-term monetary-policy "
            "and bank-margin environment indicator."
        ),
    ),
    # ---------------------------------------------------------------------
    # Eurostat macroeconomic and financial-stability controls
    # ---------------------------------------------------------------------
    SourceFile(
        file_id="eurostat_gdp_annual",
        source_name="Eurostat",
        institution="European Commission / Eurostat",
        url=(
            "https://ec.europa.eu/eurostat/api/dissemination/sdmx/3.0/"
            "data/dataflow/ESTAT/nama_10_gdp/1.0"
            "?format=tsv&compress=false"
        ),
        relative_dir="eurostat/macro",
        filename="nama_10_gdp.tsv",
        expected_format="tsv",
        mandatory=True,
        description=(
            "Annual national accounts dataset. Used to extract GDP levels "
            "and GDP growth variables."
        ),
    ),
    SourceFile(
        file_id="eurostat_unemployment_annual",
        source_name="Eurostat",
        institution="European Commission / Eurostat",
        url=(
            "https://ec.europa.eu/eurostat/api/dissemination/sdmx/3.0/"
            "data/dataflow/ESTAT/une_rt_a/1.0"
            "?format=tsv&compress=false"
        ),
        relative_dir="eurostat/macro",
        filename="une_rt_a.tsv",
        expected_format="tsv",
        mandatory=True,
        description=(
            "Annual unemployment-rate dataset. Used as a labour-market "
            "stress variable."
        ),
    ),
    SourceFile(
        file_id="eurostat_hicp_annual",
        source_name="Eurostat",
        institution="European Commission / Eurostat",
        url=(
            "https://ec.europa.eu/eurostat/api/dissemination/sdmx/3.0/"
            "data/dataflow/ESTAT/prc_hicp_aind/1.0"
            "?format=tsv&compress=false"
        ),
        relative_dir="eurostat/macro",
        filename="prc_hicp_aind.tsv",
        expected_format="tsv",
        mandatory=True,
        description=(
            "Annual HICP price index dataset. Used to build inflation " "controls."
        ),
    ),
    SourceFile(
        file_id="eurostat_house_price_index",
        source_name="Eurostat",
        institution="European Commission / Eurostat",
        url=(
            "https://ec.europa.eu/eurostat/api/dissemination/sdmx/3.0/"
            "data/dataflow/ESTAT/prc_hpi_a/1.0"
            "?format=tsv&compress=false"
        ),
        relative_dir="eurostat/macro",
        filename="prc_hpi_a.tsv",
        expected_format="tsv",
        mandatory=True,
        description=(
            "Annual house price index dataset. Used as a real-estate and "
            "collateral-value stress variable."
        ),
    ),
    SourceFile(
        file_id="eurostat_government_debt",
        source_name="Eurostat",
        institution="European Commission / Eurostat",
        url=(
            "https://ec.europa.eu/eurostat/api/dissemination/sdmx/3.0/"
            "data/dataflow/ESTAT/gov_10dd_edpt1/1.0"
            "?format=tsv&compress=false"
        ),
        relative_dir="eurostat/macro",
        filename="gov_10dd_edpt1.tsv",
        expected_format="tsv",
        mandatory=True,
        description=(
            "Government deficit and debt dataset. Used to build sovereign "
            "risk and fiscal vulnerability controls."
        ),
    ),
)


OPTIONAL_EXTENSION_SOURCES: Final[tuple[str, ...]] = (
    "NGFS public climate scenarios",
    "World Bank Open Data climate and macro indicators",
    "European Environment Agency climate indicators",
    "OECD public macro-financial datasets",
)


REJECTED_OR_RESTRICTED_SOURCES: Final[tuple[str, ...]] = (
    "Bloomberg",
    "Refinitiv Eikon",
    "S&P Capital IQ",
    "Moody's Analytics paid datasets",
    "Fitch paid datasets",
    "Haver Analytics",
    "Orbis",
    "BankFocus, unless a clearly public free subset is identified",
)


def get_sources_by_institution(institution: str) -> tuple[SourceFile, ...]:
    """
    Return approved source files for a given publishing institution.
    """
    return tuple(
        source
        for source in APPROVED_SOURCE_FILES
        if source.institution.lower() == institution.lower()
    )


def get_mandatory_sources() -> tuple[SourceFile, ...]:
    """
    Return the source files included in the first production pipeline.
    """
    return tuple(source for source in APPROVED_SOURCE_FILES if source.mandatory)


def get_source_by_id(file_id: str) -> SourceFile:
    """
    Return a source file by its internal identifier.

    Raises
    ------
    KeyError
        If no source with the requested identifier exists.
    """
    for source in APPROVED_SOURCE_FILES:
        if source.file_id == file_id:
            return source

    msg = f"Unknown source file id: {file_id}"
    raise KeyError(msg)
