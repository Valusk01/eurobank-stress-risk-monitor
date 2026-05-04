from pathlib import Path

from src.data.build_macro_panel import _clean_eurostat_value, read_eurostat_tsv


def test_clean_eurostat_value_extracts_numeric_component() -> None:
    assert _clean_eurostat_value("123.4 p") == 123.4
    assert _clean_eurostat_value(":") is None
    assert _clean_eurostat_value("") is None


def test_read_eurostat_tsv_converts_wide_to_long(tmp_path: Path) -> None:
    path = tmp_path / "sample.tsv"

    path.write_text(
        "freq,unit,geo\\TIME_PERIOD\t2020\t2021\n"
        "A,PC,IT\t1.0\t2.0 p\n"
        "A,PC,DE\t:\t3.0\n",
        encoding="utf-8",
    )

    output = read_eurostat_tsv(
        path,
        dataset_code="sample_dataset",
        indicator_family="sample_family",
    )

    assert len(output) == 3
    assert set(output["country_code"]) == {"IT", "DE"}
    assert set(output["date"]) == {"2020", "2021"}
    assert output["value"].sum() == 6.0


def test_read_eurostat_tsv_contains_expected_columns(tmp_path: Path) -> None:
    path = tmp_path / "sample.tsv"

    path.write_text(
        "freq,unit,geo\\TIME_PERIOD\t2020\n" "A,PC,IT\t1.0\n",
        encoding="utf-8",
    )

    output = read_eurostat_tsv(
        path,
        dataset_code="sample_dataset",
        indicator_family="sample_family",
    )

    expected_columns = {
        "source",
        "dataset_code",
        "indicator_family",
        "country_code",
        "date",
        "frequency",
        "value",
        "raw_value",
    }

    assert expected_columns.issubset(set(output.columns))
