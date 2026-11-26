"""Tests for the TextInsight Pro command-line interface."""

from __future__ import annotations

import json
from pathlib import Path

from main import main as cli_main


def test_cli_analyzes_sample_file_successfully(capsys, tmp_path: Path) -> None:
    sample = tmp_path / "doc.txt"
    sample.write_text(
        "Artificial intelligence powers analytics. Analytics unlock insight.",
        encoding="utf-8",
    )

    exit_code = cli_main([str(sample), "--top", "3"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "TEXTINSIGHT PRO" in captured.out
    assert "Total Words: 7" in captured.out
    assert "1. analytics — 2" in captured.out


def test_cli_json_and_output_file(capsys, tmp_path: Path) -> None:
    sample = tmp_path / "input.txt"
    sample.write_text("Hello world. Hello TextInsight!", encoding="utf-8")
    out_file = tmp_path / "out" / "report.json"

    exit_code = cli_main([str(sample), "--json", "--output", str(out_file)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert out_file.is_file()
    saved_data = json.loads(out_file.read_text(encoding="utf-8"))
    assert saved_data["total_words"] == 4
    assert "Report saved to:" in captured.out


def test_cli_missing_file_returns_nonzero_exit(capsys, tmp_path: Path) -> None:
    missing = tmp_path / "missing.txt"
    exit_code = cli_main([str(missing)])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Error:" in captured.err


def test_cli_empty_file_returns_nonzero_exit(capsys, tmp_path: Path) -> None:
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    exit_code = cli_main([str(empty)])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Validation Error:" in captured.err


def test_cli_invalid_top_argument_returns_nonzero(capsys, tmp_path: Path) -> None:
    sample = tmp_path / "valid.txt"
    sample.write_text("Valid content.", encoding="utf-8")
    exit_code = cli_main([str(sample), "--top", "0"])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "--top must be a positive integer" in captured.err
