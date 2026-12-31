#!/usr/bin/env python3
"""Shared helpers for the 软著成稿 skill."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent

SOURCE_EXTS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".java", ".kt", ".kts", ".go", ".rs", ".rb", ".php",
    ".cs", ".cpp", ".cc", ".cxx", ".c", ".h", ".hpp",
    ".swift", ".m", ".mm", ".scala", ".lua", ".r",
    ".vue", ".svelte", ".dart", ".sql", ".xml", ".gradle",
    ".html", ".css", ".scss", ".less", ".json",
}

EXCLUDE_DIRS = {
    ".git", ".svn", ".hg", ".idea", ".vscode", ".cursor",
    "node_modules", "dist", "build", "out", "target", "vendor",
    "coverage", ".next", ".nuxt", ".output", ".turbo",
    "__pycache__", ".pytest_cache", ".mypy_cache",
    "Pods", "DerivedData", ".gradle", ".dart_tool",
    "bin", "obj", "venv", ".venv", "env",
    "tests", "test", "__tests__", "docs", "design", "examples",
}

SECRET_FILE_NAMES = {
    ".env", ".env.local", ".env.production", ".env.development",
    "credentials.json", "secret.json", "secrets.json",
    "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
}

SECRET_FILE_SUFFIXES = {".pem", ".p12", ".pfx", ".key", ".jks"}

SECRET_CONTENT_PATTERNS = [
    re.compile(r"BEGIN (RSA |OPENSSH |EC )?PRIVATE KEY"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)(api[_-]?key|secret[_-]?key|access[_-]?token|client[_-]?secret)\s*[:=]\s*['\"][^'\"]{8,}"),
    re.compile(r"(?i)(password|passwd|pwd)\s*[:=]\s*['\"][^'\"]{4,}"),
]

NAME_SUFFIXES = ("软件", "系统", "平台")

FIELD_LIMITS = {
    "devHardware": (4, 50),
    "runHardware": (4, 50),
    "devOs": (4, 50),
    "devTools": (4, 50),
    "runOs": (4, 50),
    "supportSoftware": (4, 50),
    "languages": (4, 104),
    "purpose": (4, 50),
    "industry": (4, 50),
    "mainFunctions": (500, 1300),
    "techFeatures": (4, 100),
}


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def dump_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def char_count(text: str) -> int:
    return len(text or "")


def software_header(full_name: str, version: str) -> str:
    name = (full_name or "").strip()
    ver = (version or "").strip()
    if ver and not ver.upper().startswith("V") and ver[0].isdigit():
        ver = f"V{ver}"
    return f"{name}{ver}" if ver else name


def is_excluded_dir(name: str) -> bool:
    return name in EXCLUDE_DIRS or name.startswith(".")


def looks_like_secret_file(path: Path) -> bool:
    name = path.name
    if name in SECRET_FILE_NAMES or name.startswith(".env"):
        return True
    if path.suffix.lower() in SECRET_FILE_SUFFIXES:
        return True
    lowered = name.lower()
    return any(token in lowered for token in ("secret", "credential", "password", "passwd"))


def file_contains_secret(path: Path) -> bool:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    sample = text[:20000]
    return any(pattern.search(sample) for pattern in SECRET_CONTENT_PATTERNS)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def load_feature_source(root: Path, files: list[str]) -> str:
    chunks: list[str] = []
    for rel in files:
        path = root / rel
        chunks.append(rel)
        chunks.append(path.name)
        chunks.append(path.stem)
        if path.is_file():
            chunks.append(read_text(path))
    return "\n".join(chunks)


def symbol_in_source(source: str, symbol: str) -> bool:
    token = (symbol or "").strip()
    return bool(token) and token in source


def count_lines(path: Path) -> int:
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0
