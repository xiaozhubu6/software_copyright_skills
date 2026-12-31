#!/usr/bin/env python3
"""Validate that the manual draft can walk through real features."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import FIELD_LIMITS, char_count, load_feature_source, load_json, symbol_in_source

MIN_STEPS = 3
MIN_STEP_CHARS = 40
MIN_INSTALL_CHARS = 40
MIN_COMMON_CHARS = 40


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def validate(index: dict, manual: dict) -> list[str]:
    errors: list[str] = []
    features = index.get("features") or []
    screens = {item.get("id"): item for item in (index.get("screens") or [])}
    operations = manual.get("operations") or []
    project = index.get("project") or {}
    root = Path(project.get("root") or "")

    functions = (manual.get("functions") or "").strip()
    low, high = FIELD_LIMITS["mainFunctions"]
    n = char_count(functions)
    if n < low or n > high:
        fail(errors, f"manual.functions 字数为 {n}，要求 {low}—{high}")

    install = (manual.get("install") or "").strip()
    if char_count(install) < MIN_INSTALL_CHARS:
        fail(errors, "install 过短，需写出安装步骤和完成方式，外人才能装上软件")
    common_ops = (manual.get("commonOps") or "").strip()
    if char_count(common_ops) < MIN_COMMON_CHARS:
        fail(errors, "commonOps 过短，需写出启动和进入主界面的步骤")

    start_command = ((index.get("runtime") or {}).get("startCommand") or "").strip()
    if start_command and start_command not in install and start_command not in common_ops:
        fail(errors, "install 或 commonOps 未写出 runtime.startCommand，外人无法按说明书启动")

    feature_by_id = {item.get("id"): item for item in features}
    seen_features: set[str] = set()

    if not operations:
        fail(errors, "operations 不能为空，说明书必须按功能写出操作步骤")

    for operation in operations:
        feature_id = operation.get("featureId")
        feature = feature_by_id.get(feature_id)
        title = operation.get("title") or feature_id or "未命名功能"
        if not feature:
            fail(errors, f"操作 {title} 的 featureId 不在索引中: {feature_id}")
            continue
        seen_features.add(feature_id)
        if feature.get("name") and feature["name"] not in functions:
            fail(errors, f"manual.functions 未写出主要功能名称: {feature['name']}")

        steps = operation.get("steps") or []
        if len(steps) < MIN_STEPS:
            fail(errors, f"功能 {feature.get('name')} 只有 {len(steps)} 步，至少需要 {MIN_STEPS} 步才能让外人走通")

        source = load_feature_source(root, feature.get("files") or []) if root.is_dir() else ""
        allowed_screens = set(feature.get("screenIds") or [])
        for step_index, step in enumerate(steps, 1):
            step_title = step.get("title") or f"第{step_index}步"
            text = (step.get("text") or "").strip()
            labels = [str(item).strip() for item in (step.get("uiLabels") or []) if str(item).strip()]
            screen_id = step.get("screenId")
            if char_count(text) < MIN_STEP_CHARS:
                fail(errors, f"功能 {feature.get('name')} / {step_title} 说明过短，需写清入口、操作和结果")
            if not labels:
                fail(errors, f"功能 {feature.get('name')} / {step_title} 缺少 uiLabels，步骤必须点名真实界面文字或命令")
            for label in labels:
                if label not in text:
                    fail(errors, f"功能 {feature.get('name')} / {step_title} 的说明未写出界面文字: {label}")
                if source and not symbol_in_source(source, label):
                    fail(errors, f"功能 {feature.get('name')} / {step_title} 的界面文字未在源码中找到: {label}")
            if not screen_id:
                fail(errors, f"功能 {feature.get('name')} / {step_title} 缺少 screenId")
            elif screen_id not in screens:
                fail(errors, f"功能 {feature.get('name')} / {step_title} 引用了不存在的页面: {screen_id}")
            elif allowed_screens and screen_id not in allowed_screens:
                # A later result page may belong to another feature, but the first step should stay on this feature.
                if step_index == 1:
                    fail(errors, f"功能 {feature.get('name')} 的第一步页面不属于该功能: {screen_id}")

    missing = [item.get("name") or item.get("id") for item in features if item.get("id") not in seen_features]
    if missing:
        fail(errors, "说明书未覆盖主要功能: " + "、".join(missing))

    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate walkthrough quality of manual.json")
    parser.add_argument("index")
    parser.add_argument("manual")
    args = parser.parse_args()
    errors = validate(load_json(Path(args.index)), load_json(Path(args.manual)))
    if errors:
        print("MANUAL INVALID")
        for item in errors:
            print(f"- {item}")
        raise SystemExit(1)
    print("MANUAL OK")


if __name__ == "__main__":
    main()
