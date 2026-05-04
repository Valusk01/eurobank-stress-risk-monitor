from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import requests
from src.data.http_client import download_file


class FakeResponse:
    status_code = 200
    headers = {"content-type": "text/plain"}

    def __init__(self, content: bytes) -> None:
        self._content = content

    def raise_for_status(self) -> None:
        return None

    def iter_content(self, chunk_size: int) -> Any:
        del chunk_size
        yield self._content


class FakeSession:
    def __init__(self, content: bytes) -> None:
        self.content = content
        self.called = False

    def get(
        self,
        url: str,
        headers: dict[str, str],
        timeout: int,
        stream: bool,
    ) -> FakeResponse:
        del url, headers, timeout, stream
        self.called = True
        return FakeResponse(self.content)


class FailingResponse:
    status_code = 500
    headers = {"content-type": "text/plain"}

    def raise_for_status(self) -> None:
        raise requests.HTTPError("server error")

    def iter_content(self, chunk_size: int) -> Any:
        del chunk_size
        yield b""


class FailingSession:
    def get(
        self,
        url: str,
        headers: dict[str, str],
        timeout: int,
        stream: bool,
    ) -> FailingResponse:
        del url, headers, timeout, stream
        return FailingResponse()


def test_download_file_writes_file_and_metadata(tmp_path: Path) -> None:
    output_path = tmp_path / "raw" / "example.csv"
    session = FakeSession(b"hello,data\n1,2\n")

    result = download_file(
        source_id="test_source",
        url="https://example.org/test.csv",
        output_path=output_path,
        session=session,  # type: ignore[arg-type]
    )

    assert session.called is True
    assert output_path.exists()
    assert output_path.read_bytes() == b"hello,data\n1,2\n"
    assert result.bytes_written == len(b"hello,data\n1,2\n")
    assert result.metadata_path.exists()

    metadata = json.loads(result.metadata_path.read_text(encoding="utf-8"))

    assert metadata["source_id"] == "test_source"
    assert metadata["url"] == "https://example.org/test.csv"
    assert metadata["bytes_written"] == len(b"hello,data\n1,2\n")
    assert "sha256" in metadata


def test_download_file_refuses_to_overwrite_by_default(tmp_path: Path) -> None:
    output_path = tmp_path / "existing.csv"
    output_path.write_text("already here", encoding="utf-8")

    session = FakeSession(b"new content")

    try:
        download_file(
            source_id="test_source",
            url="https://example.org/test.csv",
            output_path=output_path,
            session=session,  # type: ignore[arg-type]
        )
    except FileExistsError as exc:
        assert "overwrite=False" in str(exc)
    else:
        raise AssertionError("Expected FileExistsError")


def test_download_file_raises_after_failed_retries(tmp_path: Path) -> None:
    output_path = tmp_path / "failed.csv"

    try:
        download_file(
            source_id="failing_source",
            url="https://example.org/failing.csv",
            output_path=output_path,
            session=FailingSession(),  # type: ignore[arg-type]
            max_retries=1,
        )
    except requests.HTTPError as exc:
        assert "server error" in str(exc)
    else:
        raise AssertionError("Expected HTTPError")
