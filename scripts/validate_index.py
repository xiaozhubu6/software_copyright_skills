#!/usr/bin/env python3
"""Validate index.json against schema rules and the real project files."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import (
    FIELD_LIMITS,
    NAME_SUFFIXES,
    char_count,
    file_contains_secret,
    load_feature_source,
    load_json,
    looks_like_secret_file,
    symbol_in_source,
)


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def validate(index: dict) -> list[str]:
    errors: list[str] = []
    software = index.get("software") or {}
    project = index.get("project") or {}
    runtime = index.get("runtime") or {}
    features = index.get("features") or []
    screens = index.get("screens") or []
    modules = index.get("modules") or []
    source_plan = index.get("sourcePlan") or {}

    full_name = (software.get("fullName") or "").strip()
    if not full_name:
        fail(errors, "software.fullName 不能为空")
    elif not full_name.endswith(NAME_SUFFIXES):
        fail(errors, "software.fullName 必须以 软件 / 系统 / 平台 结尾")

    if not (software.get("version") or "").strip():
        fail(errors, "software.version 不能为空")

    root = Path(project.get("root") or "")
    if not root.is_dir():
        fail(errors, f"project.root 不是有效目录: {root}")

    module_ids = {item.get("id") for item in modules}
    feature_ids = {item.get("id") for item in features}
    screen_ids = {item.get("id") for item in screens}

    if not features:
        fail(errors, "features 不能为空，说明书必须来自源码功能")

    for module in modules:
        for rel in module.get("paths") or []:
            if root.is_dir() and not (root / rel).exists():
                fail(errors, f"模块路径不存在: {rel}")

    for feature in features:
        fid = feature.get("id")
        files = feature.get("files") or []
        if not files:
            fail(errors, f"功能 {fid} 缺少 files，无法与源码对应")
        symbols = [item.strip() for item in (feature.get("symbols") or []) if str(item).strip()]
        if not symbols:
            fail(errors, f"功能 {fid} 缺少 symbols，无法证明该功能在代码里存在")
        if feature.get("moduleId") and feature.get("moduleId") not in module_ids:
            fail(errors, f"功能 {fid} 的 moduleId 不存在")
        for rel in files:
            path = root / rel
            if root.is_dir() and not path.exists():
                fail(errors, f"功能 {fid} 引用了不存在的文件: {rel}")
        if root.is_dir() and files:
            source = load_feature_source(root, files)
            missing_symbols = [item for item in symbols if not symbol_in_source(source, item)]
            if missing_symbols:
                fail(errors, f"功能 {fid} 的 symbols 未在对应源码中找到: {', '.join(missing_symbols)}")
        screen_refs = feature.get("screenIds") or []
        if not screen_refs:
            fail(errors, f"功能 {fid} 缺少 screenIds，说明书无法按页面走通")
        for sid in screen_refs:
            if sid not in screen_ids:
                fail(errors, f"功能 {fid} 引用了不存在的页面: {sid}")

    for screen in screens:
        if screen.get("featureId") and screen.get("featureId") not in feature_ids:
            fail(errors, f"页面 {screen.get('id')} 的 featureId 不存在")
        if not (screen.get("howToOpen") or "").strip():
            fail(errors, f"页面 {screen.get('id')} 缺少 howToOpen，外人不知道如何进入")

    source_files = source_plan.get("files") or []
    if not source_files:
        fail(errors, "sourcePlan.files 不能为空")
    skipped = set(source_plan.get("skippedSecretFiles") or [])
    for rel in source_files:
        path = root / rel
        if rel in skipped:
            fail(errors, f"源程序清单包含已标记密钥文件: {rel}")
        if root.is_dir() and not path.exists():
            fail(errors, f"源程序文件不存在: {rel}")
        elif path.exists() and (looks_like_secret_file(path) or file_contains_secret(path)):
            fail(errors, f"源程序文件疑似含密钥，应移入 skippedSecretFiles: {rel}")

    feature_files = {rel for feature in features for rel in (feature.get("files") or [])}
    missing_in_source = sorted(feature_files - set(source_files) - skipped)
    if missing_in_source:
        fail(errors, "以下功能文件未进入源程序清单: " + ", ".join(missing_in_source[:12]))

    limit_map = {
        "devHardware": runtime.get("devHardware"),
        "runHardware": runtime.get("runHardware"),
        "devOs": runtime.get("devOs"),
        "devTools": runtime.get("devTools"),
        "runOs": runtime.get("runOs"),
        "supportSoftware": runtime.get("supportSoftware"),
        "languages": runtime.get("languages"),
        "purpose": runtime.get("purpose"),
        "industry": runtime.get("industry"),
        "techFeatures": runtime.get("techFeatures"),
    }
    for key, value in limit_map.items():
        text = (value or "").strip()
        low, high = FIELD_LIMITS[key]
        n = char_count(text)
        if n < low or n > high:
            fail(errors, f"runtime.{key} 字数为 {n}，要求 {low}—{high}")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate 软著 index.json")
    parser.add_argument("index", help="Path to index.json")
    args = parser.parse_args()
    index = load_json(Path(args.index))
    errors = validate(index)
    if errors:
        print("INDEX INVALID")
        for item in errors:
            print(f"- {item}")
        raise SystemExit(1)
    print("INDEX OK")


if __name__ == "__main__":
    main()
