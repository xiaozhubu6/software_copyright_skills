# 软著成稿

<p align="center">
  <img src="logo.svg" alt="软著成稿" width="96" height="96" />
</p>

软著成稿读取任意项目的真实代码和界面，按模板生成与源码对应的说明书、源程序 Word 和申请表字段，解决手工整理软著材料费时、版式不统一、文档和代码对不上的问题。

## 安装

```bash
npx skills add xiaozhubu6/software_copyright_skills
```

全局安装：

```bash
npx skills add xiaozhubu6/software_copyright_skills -g
```

安装后在任意项目中对 Agent 说：

```text
给这个项目生成软著材料
```

## 它怎么工作

1. 扫描并阅读项目源码，理清结构。
2. 生成 `index.json` 功能索引，每个功能都对应真实源文件。
3. 按索引截取界面；截不到图就留占位，由用户自行粘贴。
4. 按索引生成说明书 Word、源程序 Word 和申请表字段。

不会根据用户已有的产品说明书来编写功能说明。

## 本地脚本

```bash
python3 -m pip install -r scripts/requirements.txt
python3 scripts/scan_project.py /path/to/project -o /tmp/scan.json
```

## 输出

- `<软件全称>说明书.docx`
- `<软件全称>源程序.docx`
- `申请表字段.md`
- `index.json`

第一版先出 Word，便于修改后再导出 PDF。

## 模板

- `templates/original/manual.doc`：说明书结构模板
- `templates/original/source.docx`：源程序页眉页码模板
- `templates/original/requirements.docx`：申请字段与命名要求
