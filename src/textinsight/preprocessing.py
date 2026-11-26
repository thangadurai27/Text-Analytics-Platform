"""Text validation, file loading, normalization, and tokenization utilities."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from textinsight.config import (
    DEFAULT_MAX_FILE_SIZE_MB,
    DEFAULT_MAX_TEXT_LENGTH,
    SUPPORTED_EXTENSIONS,
)

DEFAULT_MAX_FILE_BYTES = DEFAULT_MAX_FILE_SIZE_MB * 1024 * 1024

# Curated English stopwords list so analysis works offline with zero external downloads.
STOPWORDS: frozenset[str] = frozenset(
    {
        "a", "about", "above", "after", "again", "against", "all", "am", "an",
        "and", "any", "are", "aren't", "as", "at", "be", "because", "been",
        "before", "being", "below", "between", "both", "but", "by", "can",
        "can't", "cannot", "could", "couldn't", "did", "didn't", "do", "does",
        "doesn't", "doing", "don't", "down", "during", "each", "few", "for",
        "from", "further", "had", "hadn't", "has", "hasn't", "have", "haven't",
        "having", "he", "he'd", "he'll", "he's", "her", "here", "here's",
        "hers", "herself", "him", "himself", "his", "how", "how's", "i",
        "i'd", "i'll", "i'm", "i've", "if", "in", "into", "is", "isn't", "it",
        "it's", "its", "itself", "let's", "me", "more", "most", "mustn't",
        "my", "myself", "no", "nor", "not", "of", "off", "on", "once", "only",
        "or", "other", "ought", "our", "ours", "ourselves", "out", "over",
        "own", "same", "shan't", "she", "she'd", "she'll", "she's", "should",
        "shouldn't", "so", "some", "such", "than", "that", "that's", "the",
        "their", "theirs", "them", "themselves", "then", "there", "there's",
        "these", "they", "they'd", "they'll", "they're", "they've", "this",
        "those", "through", "to", "too", "under", "until", "up", "very", "was",
        "wasn't", "we", "we'd", "we'll", "we're", "we've", "were", "weren't",
        "what", "what's", "when", "when's", "where", "where's", "which",
        "while", "who", "who's", "whom", "why", "why's", "will", "with",
        "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're",
        "you've", "your", "yours", "yourself", "yourselves",
    }
)

_WORD_PATTERN = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


class TextValidationError(ValueError):
    """Raised when input text or uploaded file data fails validation."""


def validate_text(
    text: str,
    allow_empty: bool = False,
    max_length: int = DEFAULT_MAX_TEXT_LENGTH,
) -> str:
    """Validate that input is a non-empty string within allowed length bounds.

    Args:
        text: Input string to validate.
        allow_empty: When False, raises TextValidationError for empty or whitespace text.
        max_length: Maximum permitted character length.

    Returns:
        The validated input text string.

    Raises:
        TextValidationError: If text is not a string, is empty when disallowed,
            or exceeds max_length.
    """
    if not isinstance(text, str):
        raise TextValidationError("Input text must be a valid string.")

    if len(text) > max_length:
        raise TextValidationError(
            f"Input text exceeds the maximum allowed length of {max_length:,} characters."
        )

    if not allow_empty and not text.strip():
        raise TextValidationError(
            "Input text cannot be empty or contain only whitespace."
        )

    return text


def normalize_whitespace(text: str) -> str:
    """Normalize line endings and collapse repeated horizontal whitespace."""
    if not isinstance(text, str):
        raise TextValidationError("Input text must be a valid string.")
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in normalized.split("\n")]
    collapsed = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
    return collapsed.strip()


def tokenize_words(
    text: str,
    lowercase: bool = True,
    remove_stopwords: bool = False,
) -> list[str]:
    """Extract alphabetic word tokens from text while ignoring punctuation and numbers.

    Handles curly apostrophes, punctuation, digits, special symbols, and
    repeated whitespace cleanly.

    Args:
        text: Raw input text.
        lowercase: Convert tokens to lowercase when True.
        remove_stopwords: Exclude common English stopwords when True.

    Returns:
        List of extracted word tokens in order of appearance.
    """
    if not isinstance(text, str):
        raise TextValidationError("Input text must be a valid string.")

    if not text.strip():
        return []

    normalized_quotes = text.replace("\u2019", "'").replace("\u2018", "'")
    tokens = _WORD_PATTERN.findall(normalized_quotes)

    if lowercase:
        tokens = [token.lower() for token in tokens]

    if remove_stopwords:
        tokens = [token for token in tokens if token.lower() not in STOPWORDS]

    return tokens


def remove_stopwords_from_tokens(tokens: list[str]) -> list[str]:
    """Filter common English stopwords from an existing list of word tokens."""
    return [token for token in tokens if token.lower() not in STOPWORDS]


def validate_file_extension(filename: str) -> None:
    """Ensure the filename uses a supported extension (.txt)."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(SUPPORTED_EXTENSIONS)
        raise TextValidationError(
            f"Unsupported file type '{suffix or 'none'}'. Please provide a {supported} file."
        )


def decode_text_bytes(
    raw_bytes: bytes,
    filename: str = "uploaded.txt",
    max_bytes: int = DEFAULT_MAX_FILE_BYTES,
) -> str:
    """Validate and decode raw uploaded file bytes into a non-empty UTF-8 string.

    Args:
        raw_bytes: Binary file contents.
        filename: Original filename used for extension validation.
        max_bytes: Maximum allowed file size in bytes.

    Returns:
        Decoded non-empty text content.

    Raises:
        TextValidationError: If extension, size, encoding, or content is invalid.
    """
    validate_file_extension(filename)

    if len(raw_bytes) == 0:
        raise TextValidationError(f"The file '{filename}' is empty.")

    if len(raw_bytes) > max_bytes:
        max_mb = max_bytes / (1024 * 1024)
        raise TextValidationError(
            f"The file '{filename}' exceeds the {max_mb:.1f} MB size limit."
        )

    try:
        text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise TextValidationError(
            f"Unable to decode '{filename}' as UTF-8 text. Please upload a valid UTF-8 .txt file."
        ) from exc

    return validate_text(text, allow_empty=False)


def read_text_file(
    file_path: str | Path,
    max_bytes: int = DEFAULT_MAX_FILE_BYTES,
) -> str:
    """Load and validate a UTF-8 .txt file from disk.

    Args:
        file_path: Path to the target text file.
        max_bytes: Maximum allowed file size in bytes.

    Returns:
        Validated file text contents.

    Raises:
        FileNotFoundError: If the target file does not exist.
        TextValidationError: If path is not a file, extension is unsupported,
            size exceeds max_bytes, encoding is invalid, or file is empty.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: '{path}'.")

    if not path.is_file():
        raise TextValidationError(f"Path is not a file: '{path}'.")

    validate_file_extension(path.name)

    file_size = path.stat().st_size
    if file_size == 0:
        raise TextValidationError(f"The file '{path.name}' is empty.")

    if file_size > max_bytes:
        max_mb = max_bytes / (1024 * 1024)
        raise TextValidationError(
            f"The file '{path.name}' exceeds the {max_mb:.1f} MB size limit."
        )

    raw_bytes = path.read_bytes()
    return decode_text_bytes(raw_bytes, filename=path.name, max_bytes=max_bytes)


def get_preprocessing_summary(text: str) -> dict[str, Any]:
    """Compare raw whitespace-split tokens against cleaned and stopword-filtered tokens."""
    validate_text(text, allow_empty=True)
    normalized = normalize_whitespace(text)
    raw_whitespace_tokens = normalized.split() if normalized else []
    cleaned_tokens = tokenize_words(text, lowercase=True, remove_stopwords=False)
    filtered_tokens = remove_stopwords_from_tokens(cleaned_tokens)

    return {
        "raw_character_count": len(text),
        "normalized_character_count": len(normalized),
        "raw_token_count": len(raw_whitespace_tokens),
        "cleaned_token_count": len(cleaned_tokens),
        "filtered_token_count": len(filtered_tokens),
        "stopwords_removed_count": len(cleaned_tokens) - len(filtered_tokens),
        "raw_preview": raw_whitespace_tokens[:15],
        "cleaned_preview": cleaned_tokens[:15],
        "filtered_preview": filtered_tokens[:15],
    }
