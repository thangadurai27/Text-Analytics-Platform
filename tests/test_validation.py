"""Tests for file validation, error handling, and demo authentication."""

from __future__ import annotations

from pathlib import Path

import pytest

from textinsight.authentication import verify_credentials
from textinsight.preprocessing import (
    TextValidationError,
    decode_text_bytes,
    read_text_file,
    validate_text,
)


def test_missing_file_raises_file_not_found(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.txt"
    with pytest.raises(FileNotFoundError):
        read_text_file(missing)


def test_empty_file_raises_validation_error(tmp_path: Path) -> None:
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")
    with pytest.raises(TextValidationError, match="empty"):
        read_text_file(empty_file)


def test_whitespace_only_file_raises_validation_error(tmp_path: Path) -> None:
    blank_file = tmp_path / "blank.txt"
    blank_file.write_text("   \n\t  ", encoding="utf-8")
    with pytest.raises(TextValidationError, match="empty"):
        read_text_file(blank_file)


def test_invalid_file_extension_rejected(tmp_path: Path) -> None:
    csv_file = tmp_path / "notes.csv"
    csv_file.write_text("col1,col2\n1,2\n", encoding="utf-8")
    with pytest.raises(TextValidationError, match="Unsupported file type"):
        read_text_file(csv_file)


def test_invalid_utf8_encoding_rejected(tmp_path: Path) -> None:
    bad_file = tmp_path / "binary.txt"
    bad_file.write_bytes(b"\xff\xfe\x00\x80\x81")
    with pytest.raises(TextValidationError, match="UTF-8"):
        read_text_file(bad_file)


def test_oversized_payload_rejected() -> None:
    payload = b"a" * 2048
    with pytest.raises(TextValidationError, match="size limit"):
        decode_text_bytes(payload, filename="big.txt", max_bytes=1024)


def test_validate_text_length_limit() -> None:
    with pytest.raises(TextValidationError, match="maximum allowed length"):
        validate_text("abcdef", max_length=5)


def test_demo_authentication_success_and_failure() -> None:
    ok, _ = verify_credentials("demo", "TextInsight@2026")
    assert ok is True

    bad_pass, msg = verify_credentials("demo", "wrong-password")
    assert bad_pass is False
    assert "Invalid" in msg

    empty_user, _ = verify_credentials("", "TextInsight@2026")
    assert empty_user is False
