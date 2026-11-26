"""Environment and dependency verification script for TextInsight Pro."""

from __future__ import annotations

import importlib.metadata
import platform
import sys
from collections.abc import Iterable

REQUIRED_PACKAGES: tuple[tuple[str, str], ...] = (
    ("streamlit", "Streamlit"),
    ("pandas", "Pandas"),
    ("numpy", "NumPy"),
    ("plotly", "Plotly"),
    ("pytest", "Pytest"),
    ("dotenv", "python-dotenv"),
)

OPTIONAL_PACKAGES: tuple[tuple[str, str], ...] = (
    ("nltk", "NLTK"),
    ("ruff", "Ruff"),
)

_DIST_NAME_OVERRIDES: dict[str, str] = {
    "dotenv": "python-dotenv",
}


def _get_package_version(module_name: str) -> str | None:
    """Return the installed version for a Python module, or None if missing."""
    dist_name = _DIST_NAME_OVERRIDES.get(module_name, module_name)
    try:
        return importlib.metadata.version(dist_name)
    except importlib.metadata.PackageNotFoundError:
        try:
            mod = __import__(module_name)
            return str(getattr(mod, "__version__", "installed (version unknown)"))
        except ImportError:
            return None


def _check_group(packages: Iterable[tuple[str, str]], required: bool) -> list[str]:
    """Check a group of packages and return names of any missing packages."""
    missing: list[str] = []
    for module_name, display_name in packages:
        version = _get_package_version(module_name)
        if version is not None:
            print(f"[OK]      {display_name:<15} {version}")
        elif required:
            print(f"[MISSING] {display_name:<15} Not installed")
            missing.append(display_name)
        else:
            note = "Not installed (optional; built-in NLP engine active)" if module_name == "nltk" else "Not installed (optional)"
            print(f"[INFO]    {display_name:<15} {note}")
    return missing


def main() -> int:
    """Print system diagnostics and verify all required packages are available."""
    print("TEXTINSIGHT PRO — ENVIRONMENT CHECK")
    print("=" * 48)
    print(f"Python Version    : {platform.python_version()}")
    print(f"Python Executable : {sys.executable}")
    print(f"Operating System  : {platform.system()} {platform.release()} ({platform.machine()})")
    print("-" * 48)
    print("Required Packages:")
    missing_required = _check_group(REQUIRED_PACKAGES, required=True)
    print("-" * 48)
    print("Optional Packages:")
    _check_group(OPTIONAL_PACKAGES, required=False)
    print("=" * 48)

    if missing_required:
        missing_list = ", ".join(missing_required)
        print(f"FAILURE: Missing required package(s): {missing_list}")
        print("Install dependencies with: pip install -r requirements.txt")
        return 1

    print("SUCCESS: All required dependencies are installed and ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
