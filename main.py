"""Command-line interface for TextInsight Pro."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from textinsight.analyzer import analyze_text
from textinsight.preprocessing import TextValidationError, read_text_file
from textinsight.report_generator import (
    generate_json_report,
    generate_report,
    save_report_to_file,
)


def build_parser() -> argparse.ArgumentParser:
    """Create and configure the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="textinsight",
        description="TextInsight Pro — Analyze text files for word frequency, structure, and readability.",
    )
    parser.add_argument(
        "file",
        help="Path to a UTF-8 .txt file to analyze.",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="Number of top frequent words to display (default: 10).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output the complete analysis report in JSON format.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Optional output file path to save the generated report.",
    )
    parser.add_argument(
        "--no-stopwords",
        action="store_true",
        help="Exclude common English stopwords from the top word frequency ranking.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Execute the TextInsight Pro CLI workflow and return an exit status code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.top <= 0:
        print("Error: --top must be a positive integer.", file=sys.stderr)
        return 1

    try:
        text = read_text_file(args.file)
        analysis = analyze_text(
            text,
            top_n=args.top,
            remove_stopwords=args.no_stopwords,
        )
        rendered = (
            generate_json_report(analysis)
            if args.as_json
            else generate_report(analysis)
        )

        if args.output:
            saved_path = save_report_to_file(rendered, args.output)
            print(rendered)
            print(f"\nReport saved to: {saved_path}")
        else:
            print(rendered)

        return 0
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except TextValidationError as exc:
        print(f"Validation Error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"File I/O Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
