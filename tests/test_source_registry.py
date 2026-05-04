from src.data.source_registry import (
    APPROVED_SOURCE_FILES,
    REJECTED_OR_RESTRICTED_SOURCES,
    get_mandatory_sources,
    get_source_by_id,
    get_sources_by_institution,
)


def test_registry_contains_core_sources() -> None:
    institutions = {source.institution for source in APPROVED_SOURCE_FILES}

    assert "European Banking Authority" in institutions
    assert "European Central Bank" in institutions
    assert "European Commission / Eurostat" in institutions


def test_mandatory_sources_are_not_empty() -> None:
    mandatory_sources = get_mandatory_sources()

    assert mandatory_sources
    assert all(source.mandatory for source in mandatory_sources)


def test_get_source_by_id_returns_expected_source() -> None:
    source = get_source_by_id("eba_te2024_sovereign_exposures")

    assert source.filename == "tr_sov.csv"
    assert source.mandatory is True


def test_get_sources_by_institution_filters_correctly() -> None:
    sources = get_sources_by_institution("European Central Bank")

    assert sources
    assert all(source.institution == "European Central Bank" for source in sources)


def test_restricted_sources_are_documented() -> None:
    restricted_text = " ".join(REJECTED_OR_RESTRICTED_SOURCES).lower()

    assert "bloomberg" in restricted_text
    assert "refinitiv" in restricted_text
    assert "haver" in restricted_text
