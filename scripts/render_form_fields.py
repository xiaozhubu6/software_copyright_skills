#!/usr/bin/env python3
"""Render 申请表字段.md from index.json and manual.json."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import FIELD_LIMITS, char_count, load_json


LABELS = {
    "devHardware": "开发的硬件环境",
    "runHardware": "运行的硬件环境",
    "devOs": "开发该软件的操作系统",
    "devTools": "软件开发环境 / 开发工具",
    "runOs": "该软件的运行平台 / 操作系统",
    "supportSoftware": "软件运行支撑环境 / 支持软件",
    "languages": "编程语言",
    "purpose": "开发目的",
    "industry": "面向领域 / 行业",
    "mainFunctions": "软件的主要功能",
    "techFeatures": "技术特点",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 申请表字段.md")
    parser.add_argument("index")
    parser.add_argument("manual")
    parser.add_argument("-o", "--output", required=True)
    args = parser.parse_args()

    index = load_json(Path(args.index))
    manual = load_json(Path(args.manual))
    software = index["software"]
    runtime = dict(index["runtime"])
    runtime["mainFunctions"] = manual.get("functions") or ""

    lines = [
        f"# {software['fullName']} 申请表字段",
        "",
        f"- 软件全称：{software['fullName']}",
        f"- 软件简称：{software.get('shortName') or '（无）'}",
        f"- 版本号：{software['version']}",
        f"- 权利人：{software.get('owner') or '（待填）'}",
        f"- 开发完成日期：{software.get('finishDate') or '（待填）'}",
        f"- 发表状态：{software.get('publishStatus') or '（待填）'}",
        "",
        "以下字段按申请要求统计字数。汉字、字母、数字、空格、符号均计入。",
        "",
    ]

    problems = []
    for key, label in LABELS.items():
        value = (runtime.get(key) or "").strip()
        low, high = FIELD_LIMITS[key]
        n = char_count(value)
        status = "OK" if low <= n <= high else "字数不符"
        if status != "OK":
            problems.append(f"{label} 当前 {n} 字，要求 {low}—{high} 字")
        lines.extend([
            f"## {label}",
            "",
            value or "（空）",
            "",
            f"字数：{n} / {low}—{high}（{status}）",
            "",
        ])

    lines.extend([
        "## 源程序与功能对应",
        "",
    ])
    for feature in index.get("features") or []:
        files = "、".join(feature.get("files") or [])
        lines.append(f"- {feature.get('name')}：{files}")
    lines.append("")

    if problems:
        lines.extend(["## 待修正", ""] + [f"- {item}" for item in problems] + [""])

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {args.output}")
    if problems:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
