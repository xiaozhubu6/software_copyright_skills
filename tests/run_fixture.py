#!/usr/bin/env python3
"""End-to-end fixture test for scan, index, and Word generation."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
FIXTURE = ROOT / "tests" / "fixtures" / "mini-web"
OUT = ROOT / "tests" / "output-fixture"


def run(args: list[str]) -> None:
    print("+", " ".join(args))
    subprocess.check_call(args)


def main() -> None:
    if OUT.exists():
        for path in sorted(OUT.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
    (OUT / "work").mkdir(parents=True)
    (OUT / "screenshots").mkdir(parents=True)

    scan_path = OUT / "work" / "scan.json"
    run([sys.executable, str(SCRIPTS / "scan_project.py"), str(FIXTURE), "-o", str(scan_path)])
    scan = json.loads(scan_path.read_text(encoding="utf-8"))
    assert scan["type"] == "web", scan["type"]
    assert ".env" in scan["secretFiles"], scan["secretFiles"]
    source_paths = {item["path"] for item in scan["sourceFiles"]}
    assert "src/main.js" in source_paths
    assert ".env" not in source_paths

    functions = (
        "资料整理系统面向需要集中保存条目信息的个人或小型团队。用户打开系统后先进入登录界面，"
        "输入账号和密码，系统调用登录校验逻辑核对身份，校验通过后写入当前会话并进入首页。"
        "首页展示当前登录用户，并列出已经保存的资料标题。用户可以在输入框中填写新的资料标题，"
        "提交后系统把该条目标题写入本地资料列表并立即刷新页面。用户也可以执行退出操作，"
        "系统清除当前会话并返回登录界面。整个软件由登录认证模块和资料管理模块组成，"
        "登录模块负责账号核对、会话保存和退出清理，资料模块负责读取列表、追加条目和本地保存。"
        "系统以浏览器页面方式提供操作入口，登录页和首页互相切换，保证未登录用户不能直接管理资料。"
        "资料标题为空时，系统会写入默认标题，避免产生空白条目。列表区域按已保存顺序展示全部资料，"
        "方便用户核对刚刚新增的内容。本软件的主要功能就是完成身份校验、会话保持、资料新增、"
        "资料列表展示以及退出登录，所有功能都能在对应源码文件中找到实现。"
        "登录成功与失败都会给出明确的页面反馈，失败时停留在登录页并提示账号或密码错误，"
        "成功后才允许进入资料管理首页。资料数据保存在浏览器本地，刷新页面后仍可继续查看已添加条目。"
        "该系统适用于演示资料登记、条目归档和简单台账记录等场景，操作路径短，页面结构清楚。"
        "说明书将系统登录和资料管理分别写成可按步骤完成的操作。"
    )
    assert 500 <= len(functions) <= 1300, len(functions)

    index = {
        "software": {
            "fullName": "资料整理系统",
            "shortName": "资料整理",
            "version": "V1.0",
            "owner": "测试权利人",
            "finishDate": "2026-12-01",
            "publishStatus": "未发表",
        },
        "project": {
            "root": str(FIXTURE),
            "type": scan["type"],
            "languages": scan["languages"],
            "frameworks": scan["frameworks"],
            "manifests": scan["manifests"],
            "entryHints": scan["entryHints"],
        },
        "modules": [
            {
                "id": "auth",
                "name": "登录认证",
                "paths": ["src/auth.js"],
                "responsibility": "校验账号、保存会话并支持退出",
            },
            {
                "id": "archive",
                "name": "资料管理",
                "paths": ["src/archive.js"],
                "responsibility": "读取和新增资料条目",
            },
        ],
        "features": [
            {
                "id": "login",
                "name": "系统登录",
                "moduleId": "auth",
                "summary": "用户输入账号密码后进入系统",
                "files": ["src/auth.js", "src/main.js"],
                "symbols": ["login", "renderLogin"],
                "screenIds": ["login"],
            },
            {
                "id": "archive",
                "name": "资料管理",
                "moduleId": "archive",
                "summary": "登录后新增并查看资料条目",
                "files": ["src/archive.js", "src/main.js"],
                "symbols": ["listItems", "addItem", "renderHome"],
                "screenIds": ["home"],
            },
        ],
        "screens": [
            {
                "id": "login",
                "name": "系统登录界面",
                "featureId": "login",
                "route": "/",
                "howToOpen": "启动后打开首页即进入登录界面",
                "screenshot": "",
            },
            {
                "id": "home",
                "name": "资料管理首页",
                "featureId": "archive",
                "route": "/",
                "howToOpen": "登录成功后进入首页",
                "screenshot": "",
            },
        ],
        "sourcePlan": {
            "files": [
                "src/main.js",
                "src/auth.js",
                "src/archive.js",
                "src/style.css",
                "index.html",
            ],
            "skippedSecretFiles": [".env"],
            "excludedDirs": ["node_modules"],
            "totalLines": scan["totalLines"],
        },
        "runtime": {
            "devHardware": "Intel i7，内存16GB，硬盘512GB",
            "runHardware": "Intel i5，内存8GB，硬盘256GB",
            "devOs": "macOS 14",
            "devTools": "VS Code、Python 3",
            "runOs": "Windows 10或macOS 12以上",
            "supportSoftware": "Chrome浏览器",
            "languages": "JavaScript、HTML、CSS",
            "purpose": "集中整理和查阅项目资料",
            "industry": "软件与信息技术服务",
            "techFeatures": "登录与资料管理模块分离，页面按会话状态切换",
            "startCommand": "python3 -m http.server 4173",
            "urls": ["http://127.0.0.1:4173"],
        },
        "evidenceNotes": [
            "登录功能对应 src/auth.js 与 src/main.js",
            "资料管理对应 src/archive.js 与 src/main.js",
        ],
    }
    index_path = OUT / "index.json"
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    run([sys.executable, str(SCRIPTS / "validate_index.py"), str(index_path)])

    manual = {
        "intro": "资料整理系统采用浏览器页面实现登录和资料管理，前端使用 JavaScript 完成会话校验与本地资料保存。",
        "network": "本软件为本地页面应用，在可打开本机服务地址的网络环境中运行。",
        "functions": functions,
        "techFeatures": [
            "登录认证与资料管理分别实现，页面按会话状态切换。",
            "资料列表保存在浏览器本地，刷新后仍可继续查看。",
        ],
        "install": "进入项目目录后执行 python3 -m http.server 4173，确认终端已监听该端口，即表示本地页面服务安装并启动完成。",
        "commonOps": "执行启动命令后，用浏览器访问 http://127.0.0.1:4173。未登录时进入登录页，登录成功后进入资料管理首页。",
        "operations": [
            {
                "featureId": "login",
                "title": "系统登录",
                "steps": [
                    {
                        "title": "进入登录页",
                        "text": "启动服务并打开系统后，进入资料整理系统登录界面。页面上有账号、密码输入框和登录按钮。",
                        "screenId": "login",
                        "caption": "系统登录界面",
                        "uiLabels": ["账号", "密码", "登录"],
                    },
                    {
                        "title": "输入账号密码并登录",
                        "text": "在账号框输入账号，在密码框输入密码，然后点击登录。系统会核对账号和密码是否正确。",
                        "screenId": "login",
                        "caption": "系统登录界面",
                        "uiLabels": ["账号", "密码", "登录"],
                    },
                    {
                        "title": "确认登录结果",
                        "text": "校验通过后进入首页，页面显示当前用户，并列出资料标题输入框；失败时停留在登录页并提示账号或密码错误。",
                        "screenId": "home",
                        "caption": "资料管理首页",
                        "uiLabels": ["当前用户"],
                    },
                ],
            },
            {
                "featureId": "archive",
                "title": "资料管理",
                "steps": [
                    {
                        "title": "进入资料管理首页",
                        "text": "登录成功后进入资料管理首页。页面显示当前用户，并提供资料标题输入框和新增资料按钮。",
                        "screenId": "home",
                        "caption": "资料管理首页",
                        "uiLabels": ["当前用户", "资料标题", "新增资料"],
                    },
                    {
                        "title": "新增一条资料",
                        "text": "在资料标题输入框填写标题，然后点击新增资料。系统会把该条目标题写入本地资料列表。",
                        "screenId": "home",
                        "caption": "资料管理首页",
                        "uiLabels": ["资料标题", "新增资料"],
                    },
                    {
                        "title": "核对列表并退出",
                        "text": "新增完成后，列表中显示刚写入的资料标题，便于核对本次操作结果。如需离开，点击退出，系统清除会话并返回登录界面。",
                        "screenId": "home",
                        "caption": "资料管理首页",
                        "uiLabels": ["退出"],
                    },
                ],
            },
        ],
    }
    manual_path = OUT / "work" / "manual.json"
    manual_path.write_text(json.dumps(manual, ensure_ascii=False, indent=2), encoding="utf-8")
    run([sys.executable, str(SCRIPTS / "validate_manual.py"), str(index_path), str(manual_path)])

    run([
        sys.executable, str(SCRIPTS / "render_manual_docx.py"),
        str(index_path), str(manual_path),
        "-o", str(OUT / "资料整理系统说明书.docx"),
        "--screenshots", str(OUT),
    ])
    run([
        sys.executable, str(SCRIPTS / "extract_source.py"),
        str(index_path), "-o", str(OUT / "work" / "source-pages.json"),
    ])
    run([
        sys.executable, str(SCRIPTS / "render_source_docx.py"),
        str(index_path), str(OUT / "work" / "source-pages.json"),
        "-o", str(OUT / "资料整理系统源程序.docx"),
    ])
    run([
        sys.executable, str(SCRIPTS / "render_form_fields.py"),
        str(index_path), str(manual_path),
        "-o", str(OUT / "申请表字段.md"),
    ])
    run([sys.executable, str(SCRIPTS / "validate_outputs.py"), str(OUT)])

    from docx import Document
    source_doc = Document(str(OUT / "资料整理系统源程序.docx"))
    blank = [p.text for p in source_doc.paragraphs if not p.text.strip()]
    assert not blank, blank
    pages = json.loads((OUT / "work" / "source-pages.json").read_text(encoding="utf-8"))
    assert all(line.strip() for page in pages["pages"] for line in page)
    header_xml = source_doc.sections[0].header._element.xml
    assert "资料整理系统V1.0" in header_xml
    manual_doc = Document(str(OUT / "资料整理系统说明书.docx"))
    manual_text = "\n".join(p.text for p in manual_doc.paragraphs)
    assert "说" in manual_text and "明" in manual_text and "书" in manual_text
    assert "1 简介" in manual_text
    assert "1.1 系统介绍" in manual_text
    assert "6 应用系统操作" in manual_text
    assert "软件开发的背景技术" not in manual_text
    assert "文字、软件操作界面截图" not in manual_text
    assert "数据图表相结合进行说明" not in manual_text
    assert "提供完整的界面截图" not in manual_text
    assert "2 安装环境要求" in manual_text
    assert "目录" in manual_text
    assert "TOC" in manual_doc.element.xml
    assert len(manual_doc.sections) >= 3
    print("FIXTURE OK")


if __name__ == "__main__":
    main()
