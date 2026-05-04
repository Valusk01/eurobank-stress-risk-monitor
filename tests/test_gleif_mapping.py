from src.data.download_gleif import _extract_lei_record


def test_extract_lei_record_success() -> None:
    payload = {
        "data": {
            "attributes": {
                "entity": {
                    "legalName": {"name": "Example Bank S.A."},
                    "legalJurisdiction": "IT",
                    "status": "ACTIVE",
                },
                "registration": {"status": "ISSUED"},
            }
        }
    }

    output = _extract_lei_record("TESTLEI123", payload)

    assert output["lei_code"] == "TESTLEI123"
    assert output["entity_name"] == "Example Bank S.A."
    assert output["legal_jurisdiction"] == "IT"
    assert output["gleif_lookup_success"] is True


def test_extract_lei_record_empty_response() -> None:
    output = _extract_lei_record("TESTLEI123", {"data": None})

    assert output["lei_code"] == "TESTLEI123"
    assert output["entity_name"] == ""
    assert output["gleif_lookup_success"] is False
