from src.data.download_climate import (
    climate_download_is_deferred,
    get_climate_source_notes,
)
from src.data.download_eba import get_eba_sources
from src.data.download_ecb import get_ecb_sources
from src.data.download_eurostat import get_eurostat_sources


def test_eba_sources_are_registered() -> None:
    sources = get_eba_sources()

    assert sources
    assert any(source.filename == "tr_sov.csv" for source in sources)
    assert any(source.filename == "tr_oth.csv" for source in sources)


def test_ecb_sources_are_registered() -> None:
    sources = get_ecb_sources()

    assert sources
    assert any(source.file_id == "ecb_main_refinancing_rate" for source in sources)


def test_eurostat_sources_are_registered() -> None:
    sources = get_eurostat_sources()

    assert sources
    assert any(source.file_id == "eurostat_gdp_annual" for source in sources)
    assert any(source.file_id == "eurostat_unemployment_annual" for source in sources)


def test_climate_download_is_deferred_with_notes() -> None:
    notes = get_climate_source_notes()

    assert climate_download_is_deferred() is True
    assert notes
    assert any("NGFS" in note.source_name for note in notes)
