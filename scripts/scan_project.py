#!/usr/bin/env python3
"""Scan a project and emit objective facts for index building."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from common import (
    SOURCE_EXTS,
    count_lines,
    dump_json,
    file_contains_secret,
    is_excluded_dir,
    looks_like_secret_file,
)

LANG_BY_EXT = {
    ".py": "Python",
    ".js": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".go": "Go",
    ".rs": "Rust",
    ".rb": "Ruby",
    ".php": "PHP",
    ".cs": "C#",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".c": "C",
    ".h": "C/C++",
    ".hpp": "C++",
    ".swift": "Swift",
    ".m": "Objective-C",
    ".mm": "Objective-C++",
    ".dart": "Dart",
    ".vue": "Vue",
    ".scala": "Scala",
    ".sql": "SQL",
}

MANIFEST_NAMES = {
    "package.json", "pnpm-lock.yaml", "yarn.lock", "package-lock.json",
    "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle",
    "go.mod", "Cargo.toml", "requirements.txt", "pyproject.toml",
    "Pipfile", "composer.json", "Gemfile", "pubspec.yaml",
    "AndroidManifest.xml", "Info.plist", "Podfile",
}


def iter_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(is_excluded_dir(part) for part in path.relative_to(root).parts[:-1]):
            continue
        yield path


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def _package_deps(path: Path) -> dict:
    data = _read_json(path)
    deps = {}
    deps.update(data.get("dependencies") or {})
    deps.update(data.get("devDependencies") or {})
    return deps


def detect_frameworks(root: Path, manifests: list[str]) -> list[str]:
    found: list[str] = []
    mapping = {
        "electron": "Electron",
        "react-native": "React Native",
        "expo": "Expo",
        "next": "Next.js",
        "nuxt": "Nuxt",
        "react": "React",
        "vue": "Vue",
        "@angular/core": "Angular",
        "svelte": "Svelte",
        "vite": "Vite",
        "express": "Express",
        "koa": "Koa",
        "electron-builder": "Electron",
    }
    package_files = [root / rel for rel in manifests if Path(rel).name == "package.json"]
    if (root / "package.json").exists() and (root / "package.json") not in package_files:
        package_files.append(root / "package.json")
    for pkg in package_files:
        deps = _package_deps(pkg)
        for key, label in mapping.items():
            if key in deps and label not in found:
                found.append(label)
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        text = pyproject.read_text(encoding="utf-8", errors="ignore").lower()
        if "pywebview" in text and "pywebview" not in found:
            found.append("pywebview")
        if "fastapi" in text and "FastAPI" not in found:
            found.append("FastAPI")
    if (root / "pubspec.yaml").exists() and "Flutter" not in found:
        found.append("Flutter")
    if (root / "go.mod").exists() and "Go Modules" not in found:
        found.append("Go Modules")
    if "pom.xml" in manifests and "Maven" not in found:
        found.append("Maven")
    return found


def detect_type(root: Path, frameworks: list[str], files: list[Path]) -> str:
    names = {p.name for p in files}
    suffixes = {p.suffix.lower() for p in files}
    mobile = bool(
        {"React Native", "Expo", "Flutter"} & set(frameworks)
        or "AndroidManifest.xml" in names
        or "pubspec.yaml" in names
        or (root / "ios").exists()
        or (root / "android").exists()
    )
    desktop = bool(
        {"Electron", "pywebview"} & set(frameworks)
        or (root / "src-tauri").exists()
    )
    web = bool(
        {"React", "Vue", "Angular", "Svelte", "Next.js", "Nuxt", "Vite"} & set(frameworks)
        or "index.html" in names
        or ".html" in suffixes
    )
    kinds = [k for k, flag in (("mobile", mobile), ("desktop", desktop), ("web", web)) if flag]
    if len(kinds) > 1:
        return "mixed"
    if kinds:
        return kinds[0]
    if any(p.suffix.lower() in {".py", ".go", ".rs", ".java"} for p in files):
        return "cli"
    return "unknown"


def entry_hints(root: Path, files: list[Path]) -> list[str]:
    hints: list[str] = []
    candidates = [
        "package.json", "src/main.ts", "src/main.js", "src/main.tsx",
        "src/index.ts", "src/index.js", "src/App.tsx", "src/App.vue",
        "main.py", "app.py", "manage.py", "cmd/main.go", "main.go",
        "lib/main.dart", "src/main.rs",
    ]
    for rel in candidates:
        if (root / rel).exists():
            hints.append(rel)
    package_files = [root / "package.json"]
    package_files.extend(sorted(root.glob("*/package.json")))
    for pkg in package_files:
        if not pkg.exists():
            continue
        data = _read_json(pkg)
        scripts = data.get("scripts") or {}
        prefix = "" if pkg.parent == root else f"{pkg.parent.relative_to(root).as_posix()}: "
        for key in ("dev", "start", "serve"):
            if key in scripts:
                hints.append(f"{prefix}npm run {key} -> {scripts[key]}")
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        text = pyproject.read_text(encoding="utf-8", errors="ignore")
        in_scripts = False
        for raw in text.splitlines():
            line = raw.strip()
            if line.startswith("[project.scripts]"):
                in_scripts = True
                continue
            if in_scripts and line.startswith("["):
                break
            if in_scripts and "=" in line and not line.startswith("#"):
                name = line.split("=", 1)[0].strip()
                if name:
                    hints.append(name)
    if (root / "src").exists():
        for path in sorted((root / "src").rglob("__main__.py")):
            hints.append(path.relative_to(root).as_posix())
            break
    return hints[:20]


def scan(root: Path) -> dict:
    root = root.resolve()
    source_files = []
    secret_files = []
    manifests = []
    lang_counter: Counter[str] = Counter()
    all_files = list(iter_files(root))

    for path in all_files:
        rel = path.relative_to(root).as_posix()
        if path.name in MANIFEST_NAMES:
            manifests.append(rel)
        if looks_like_secret_file(path) or (
            path.suffix.lower() in SOURCE_EXTS and file_contains_secret(path)
        ):
            secret_files.append(rel)
            continue
        if path.suffix.lower() not in SOURCE_EXTS:
            continue
        if path.stat().st_size > 1_500_000:
            continue
        lines = count_lines(path)
        lang = LANG_BY_EXT.get(path.suffix.lower())
        if lang:
            lang_counter[lang] += lines
        source_files.append({
            "path": rel,
            "lines": lines,
            "bytes": path.stat().st_size,
            "language": lang or path.suffix.lower().lstrip("."),
        })

    source_files.sort(key=lambda item: item["path"])
    frameworks = detect_frameworks(root, manifests)
    project_type = detect_type(root, frameworks, all_files)
    languages = [name for name, _ in lang_counter.most_common()]

    name_hints = [root.name]
    pkg = root / "package.json"
    if pkg.exists():
        try:
            data = json.loads(pkg.read_text(encoding="utf-8"))
            if data.get("name"):
                name_hints.append(str(data["name"]))
            if data.get("description"):
                name_hints.append(str(data["description"]))
        except json.JSONDecodeError:
            pass

    return {
        "root": str(root),
        "type": project_type,
        "languages": languages,
        "frameworks": frameworks,
        "manifests": sorted(set(manifests)),
        "entryHints": entry_hints(root, all_files),
        "nameHints": name_hints,
        "sourceFiles": source_files,
        "secretFiles": sorted(set(secret_files)),
        "sourceFileCount": len(source_files),
        "totalLines": sum(item["lines"] for item in source_files),
        "notes": [
            "索引中的功能必须能在 sourceFiles 中找到对应路径。",
            "secretFiles 不得进入 sourcePlan.files。",
            "不要根据用户已有说明书补充 sourceFiles 中不存在的功能。",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan a project for 软著 index building")
    parser.add_argument("project", help="Project root directory")
    parser.add_argument("-o", "--output", required=True, help="Output scan.json path")
    args = parser.parse_args()
    root = Path(args.project)
    if not root.is_dir():
        raise SystemExit(f"项目目录不存在: {root}")
    dump_json(Path(args.output), scan(root))
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
